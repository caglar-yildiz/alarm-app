#!/usr/bin/env python3
"""Sets BENG's price, availability and Premium subscriptions through the App Store Connect API.

    pricing.py

- The app: free, in every territory except China mainland (no ICP filing) and in new territories.
- Subscription group "BENG Premium" with a yearly and a monthly plan (the product IDs the app uses),
  names and descriptions in 14 languages, and available where the app is.
- Prices per territory as on Google Play (play-console/console-answers.md, "Prices"): the US and
  Türkiye in local currency, the other listed countries by tier from their USD amount, every other
  territory at Apple's equivalent of the base price.
- A one-week free trial for new subscribers on both plans.

Each part is skipped when it is already there, so the run can be repeated after a failure.
Needs ASC_KEY_ID, ASC_ISSUER_ID and ASC_KEY_P8.
"""
import json, sys, urllib.error, urllib.request

from signing import API, token

BUNDLE_ID = "com.caglaryildiz.alarm"
EXCLUDED = {"CHN"}
GROUP = "BENG Premium"
REVIEW_NOTE = "Unlocks the Premium missions (shapes, QR code, shake, steps), the extra tones and the wake check."

# (reference name, product id, period, group level: 1 is the highest tier)
PLANS = [("BENG Premium Yearly", "com.caglaryildiz.alarm.premium.yearly", "ONE_YEAR", 1),
         ("BENG Premium Monthly", "com.caglaryildiz.alarm.premium.monthly", "ONE_MONTH", 2)]

# Prices in USD by tier (monthly, yearly), and the territories of each tier (ISO 3166-1 alpha-3).
BASE = (2.99, 19.99)
TIERS = {
    (3.99, 24.99): "USA CHE NOR DNK LUX ISL LIE",
    (2.49, 15.99): "JPN KOR TWN ITA ESP PRT SAU BHR OMN CZE SVN EST",
    (1.69, 10.99): "POL GRC HUN ROU HRV CHL URY MYS MEX CRI",
    (0.99, 6.99): "BRA ARG COL PER THA ZAF KAZ",
    (0.79, 4.99): "IDN IND VNM PHL EGY PAK BGD NGA KEN MAR",
}
LOCAL = {"TUR": (70.00, 449.99)}

# Per locale: yearly name, monthly name, description (max 30 / 30 / 45 characters).
TEXTS = {
    "en-US": ("Premium Yearly", "Premium Monthly", "All missions, tones and the wake check"),
    "tr": ("Yıllık Premium", "Aylık Premium", "Tüm görevler, sesler ve uyanıklık kontrolü"),
    "de-DE": ("Premium jährlich", "Premium monatlich", "Alle Aufgaben, Töne und die Wachkontrolle"),
    "fr-FR": ("Premium annuel", "Premium mensuel", "Missions, sonneries et contrôle d’éveil"),
    "es-MX": ("Premium anual", "Premium mensual", "Misiones, tonos y control de despertar"),
    "it": ("Premium annuale", "Premium mensile", "Missioni, suonerie e controllo risveglio"),
    "pt-BR": ("Premium anual", "Premium mensal", "Missões, toques e checagem de despertar"),
    "nl-NL": ("Premium per jaar", "Premium per maand", "Alle opdrachten, tonen en de wakkercheck"),
    "ja": ("プレミアム年額", "プレミアム月額", "すべてのミッション、着信音、起床チェック"),
    "ko": ("프리미엄 연간", "프리미엄 월간", "모든 미션, 알람음, 기상 확인"),
    "zh-Hant": ("進階版年繳", "進階版月繳", "所有任務、鈴聲與清醒確認"),
    "ar-SA": ("بريميوم سنوي", "بريميوم شهري", "كل المهام والنغمات والتحقق من الاستيقاظ"),
    "th": ("พรีเมียมรายปี", "พรีเมียมรายเดือน", "ทุกภารกิจ เสียงปลุก และการตรวจว่าตื่น"),
    "id": ("Premium Tahunan", "Premium Bulanan", "Semua misi, nada, dan cek bangun"),
}


def call(method, path, body=None, allow=()):
    if path.startswith("https://"):
        url = path
    elif path.startswith("/v2/"):
        url = API.rsplit("/v1", 1)[0] + path
    else:
        url = API + path
    request = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request) as response:
            text = response.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode()[:3000]
        if error.code in allow:
            return {"error": error.code, "detail": detail}
        sys.exit(f"{method} {path} answered {error.code}: {detail}")


def every(path):
    """All items of a list, following the pages; included items are merged into one list as well."""
    items, included, url = [], [], path
    while url:
        page = call("GET", url)
        items += page.get("data", [])
        included += page.get("included", [])
        url = page.get("links", {}).get("next")
    return items, included


def price(point):
    return float(point["attributes"]["customerPrice"])


def nearest(points, amount):
    return min(points, key=lambda p: abs(price(p) - amount))


def territory_of(point, included=()):
    data = point.get("relationships", {}).get("territory", {}).get("data")
    return data["id"] if data else None


def app_price_and_availability(app, territories):
    # Free.
    schedule = call("GET", f"/apps/{app}/appPriceSchedule?include=manualPrices", allow=(404,))
    if schedule.get("included"):
        print("App price: already set")
    else:
        points, _ = every(f"/apps/{app}/appPricePoints?filter[territory]=USA&limit=200")
        free = next(p for p in points if price(p) == 0)
        call("POST", "/appPriceSchedules", {
            "data": {"type": "appPriceSchedules", "relationships": {
                "app": {"data": {"type": "apps", "id": app}},
                "baseTerritory": {"data": {"type": "territories", "id": "USA"}},
                "manualPrices": {"data": [{"type": "appPrices", "id": "${free}"}]}}},
            "included": [{"type": "appPrices", "id": "${free}", "attributes": {"startDate": None},
                          "relationships": {"appPricePoint": {"data": {"type": "appPricePoints", "id": free["id"]}}}}]})
        print("App price: free")

    # Every territory but China mainland.
    current = call("GET", f"/apps/{app}/appAvailabilityV2", allow=(404,)).get("data")
    if current:
        existing, _ = every(f"/v2/appAvailabilities/{current['id']}/territoryAvailabilities?include=territory&limit=200")
        changed = 0
        for item in existing:
            code = item["relationships"]["territory"]["data"]["id"]
            wanted = code not in EXCLUDED
            if item["attributes"].get("available") != wanted:
                call("PATCH", f"/territoryAvailabilities/{item['id']}", {"data": {"type": "territoryAvailabilities",
                     "id": item["id"], "attributes": {"available": wanted}}})
                changed += 1
        print(f"Availability: already set up, {changed} territories changed")
    else:
        included = [{"type": "territoryAvailabilities", "id": f"${{{code}}}",
                     "attributes": {"available": code not in EXCLUDED},
                     "relationships": {"territory": {"data": {"type": "territories", "id": code}}}}
                    for code in territories]
        call("POST", "/v2/appAvailabilities", {
            "data": {"type": "appAvailabilities", "attributes": {"availableInNewTerritories": True}, "relationships": {
                "app": {"data": {"type": "apps", "id": app}},
                "territoryAvailabilities": {"data": [{"type": "territoryAvailabilities", "id": i["id"]} for i in included]}}},
            "included": included})
    print(f"Availability: {len(territories) - len(EXCLUDED)} territories (all but China mainland), and new ones")


def subscriptions(app, territories):
    groups, _ = every(f"/apps/{app}/subscriptionGroups?limit=50")
    group = next((g for g in groups if g["attributes"]["referenceName"] == GROUP), None)
    if group is None:
        group = call("POST", "/subscriptionGroups", {"data": {"type": "subscriptionGroups",
                     "attributes": {"referenceName": GROUP},
                     "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})["data"]
        print(f"Subscription group '{GROUP}' created")
    names, _ = every(f"/subscriptionGroups/{group['id']}/subscriptionGroupLocalizations?limit=50")
    have = {n["attributes"]["locale"] for n in names}
    for locale in TEXTS:
        if locale not in have:
            call("POST", "/subscriptionGroupLocalizations", {"data": {"type": "subscriptionGroupLocalizations",
                 "attributes": {"locale": locale, "name": GROUP},
                 "relationships": {"subscriptionGroup": {"data": {"type": "subscriptionGroups", "id": group["id"]}}}}})
    print(f"Group name in {len(TEXTS)} languages")

    existing, _ = every(f"/subscriptionGroups/{group['id']}/subscriptions?limit=50")
    for index, (reference, product, period, level) in enumerate(PLANS):
        plan = next((s for s in existing if s["attributes"]["productId"] == product), None)
        if plan is None:
            plan = call("POST", "/subscriptions", {"data": {"type": "subscriptions", "attributes": {
                "name": reference, "productId": product, "subscriptionPeriod": period, "groupLevel": level,
                "familySharable": False, "reviewNote": REVIEW_NOTE},
                "relationships": {"group": {"data": {"type": "subscriptionGroups", "id": group["id"]}}}}})["data"]
            print(f"{reference}: created")
        plan_id = plan["id"]

        texts, _ = every(f"/subscriptions/{plan_id}/subscriptionLocalizations?limit=50")
        have = {t["attributes"]["locale"] for t in texts}
        for locale, (yearly, monthly, description) in TEXTS.items():
            if locale not in have:
                call("POST", "/subscriptionLocalizations", {"data": {"type": "subscriptionLocalizations",
                     "attributes": {"locale": locale, "name": yearly if index == 0 else monthly, "description": description},
                     "relationships": {"subscription": {"data": {"type": "subscriptions", "id": plan_id}}}}})
        print(f"{reference}: name and description in {len(TEXTS)} languages")

        availability = call("GET", f"/subscriptions/{plan_id}/subscriptionAvailability", allow=(404,)).get("data")
        if not availability:
            call("POST", "/subscriptionAvailabilities", {"data": {"type": "subscriptionAvailabilities",
                 "attributes": {"availableInNewTerritories": True}, "relationships": {
                     "subscription": {"data": {"type": "subscriptions", "id": plan_id}},
                     "availableTerritories": {"data": [{"type": "territories", "id": c}
                                                       for c in territories if c not in EXCLUDED]}}}})
        print(f"{reference}: available in {len(territories) - len(EXCLUDED)} territories")

        # The price tables are (monthly, yearly).
        set_prices(plan_id, reference, 1 if period == "ONE_YEAR" else 0, territories)

        offers = call("GET", f"/subscriptions/{plan_id}/introductoryOffers?limit=1")
        if offers.get("data"):
            print(f"{reference}: free trial already there")
        else:
            result = call("POST", "/subscriptionIntroductoryOffers", {"data": {"type": "subscriptionIntroductoryOffers",
                          "attributes": {"duration": "ONE_WEEK", "offerMode": "FREE_TRIAL", "numberOfPeriods": 1},
                          "relationships": {"subscription": {"data": {"type": "subscriptions", "id": plan_id}}}}},
                          allow=(409, 422))
            if "error" not in result:
                print(f"{reference}: one-week free trial in every territory")
            else:
                # Older API behaviour: one offer per territory.
                for code in territories:
                    if code in EXCLUDED:
                        continue
                    call("POST", "/subscriptionIntroductoryOffers", {"data": {"type": "subscriptionIntroductoryOffers",
                         "attributes": {"duration": "ONE_WEEK", "offerMode": "FREE_TRIAL", "numberOfPeriods": 1},
                         "relationships": {"subscription": {"data": {"type": "subscriptions", "id": plan_id}},
                                           "territory": {"data": {"type": "territories", "id": code}}}}})
                print(f"{reference}: one-week free trial in {len(territories) - len(EXCLUDED)} territories")


def set_prices(plan_id, reference, index, territories):
    if call("GET", f"/subscriptions/{plan_id}/prices?limit=1").get("data"):
        print(f"{reference}: prices already set")
        return
    us_points, _ = every(f"/subscriptions/{plan_id}/pricePoints?filter[territory]=USA&limit=200")

    def equalized(amount):
        """Apple's equivalents of the US price point nearest [amount], by territory."""
        point = nearest(us_points, amount)
        others, _ = every(f"/subscriptionPricePoints/{point['id']}/equalizations?include=territory&limit=200")
        result = {territory_of(p): p for p in others}
        result["USA"] = point
        return result

    base = equalized(BASE[index])
    by_tier = {codes: equalized(amounts[index]) for amounts, codes in TIERS.items()}
    chosen = {}
    for code in territories:
        if code in EXCLUDED:
            continue
        if code in LOCAL:
            local, _ = every(f"/subscriptions/{plan_id}/pricePoints?filter[territory]={code}&limit=200")
            chosen[code] = nearest(local, LOCAL[code][index])
            continue
        tier = next((codes for codes in TIERS.values() if code in codes.split()), None)
        table = by_tier[tier] if tier else base
        if code in table:
            chosen[code] = table[code]
    for code, point in chosen.items():
        call("POST", "/subscriptionPrices", {"data": {"type": "subscriptionPrices",
             "attributes": {"startDate": None, "preserveCurrentPrice": False}, "relationships": {
                 "subscription": {"data": {"type": "subscriptions", "id": plan_id}},
                 "subscriptionPricePoint": {"data": {"type": "subscriptionPricePoints", "id": point["id"]}},
                 "territory": {"data": {"type": "territories", "id": code}}}}})
    usa, tur = chosen.get("USA"), chosen.get("TUR")
    print(f"{reference}: prices set in {len(chosen)} territories "
          f"(US {price(usa) if usa else '?'} USD, Türkiye {price(tur) if tur else '?'} TRY)")


def main():
    app = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]["id"]
    territories = [t["id"] for t in every("/territories?limit=200")[0]]
    print(f"{len(territories)} territories")
    app_price_and_availability(app, territories)
    subscriptions(app, territories)
    print("Done. Still to do: a review screenshot for each subscription (comes with the screenshots step).")


if __name__ == "__main__":
    main()
