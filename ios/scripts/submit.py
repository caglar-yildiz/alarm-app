#!/usr/bin/env python3
"""Checks that BENG 1.0.0 is ready for App Review and, when asked, sends it with the subscriptions.

    submit.py           only checks and prints what is ready and what is missing
    submit.py --submit  also attaches the newest 1.0.0 build, adds both subscriptions and submits

Apple wants an app's first subscriptions reviewed together with a version, so the subscriptions are
submitted first and then the version, in one review submission. Safe to run again: whatever is
already attached or submitted is left as it is. Needs ASC_KEY_ID, ASC_ISSUER_ID and ASC_KEY_P8.
"""
import json, sys, urllib.error, urllib.request

from signing import API, token

BUNDLE_ID = "com.caglaryildiz.alarm"
VERSION = "1.0.0"
PRODUCTS = ("com.caglaryildiz.alarm.premium.yearly", "com.caglaryildiz.alarm.premium.monthly")
SCREENSHOTS = "APP_IPHONE_67"


def call(method, path, body=None, allow=()):
    request = urllib.request.Request(API + path, method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + token(),
                                              "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request) as response:
            text = response.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode()[:3000]
        if error.code in allow:
            return {"error": error.code, "detail": detail}
        sys.exit(f"{method} {path} answered {error.code}: {detail}")


def explain(plan, shot, group):
    """Prints the parts of a subscription App Store Connect looks at, to find what it still misses."""
    if shot:
        delivery = (shot["attributes"].get("assetDeliveryState") or {})
        print(f"    review screenshot: {delivery.get('state')} {delivery.get('errors') or ''}")
    for localization in call("GET", f"/subscriptions/{plan['id']}/subscriptionLocalizations?limit=50")["data"]:
        a = localization["attributes"]
        if a.get("state") != "APPROVED":
            print(f"    localization {a['locale']}: {a.get('state')}, name {a.get('name')!r}, description {a.get('description')!r}")
    prices = call("GET", f"/subscriptions/{plan['id']}/prices?limit=200&include=territory")
    print(f"    prices: {len(prices['data'])}{'+' if prices.get('links', {}).get('next') else ''}")
    for item in prices["data"]:
        territory = (item["relationships"].get("territory", {}).get("data") or {}).get("id")
        if territory in ("USA", "TUR") or item is prices["data"][0]:
            print(f"    price {territory}: {item['attributes']}")
    print(f"    prices with a start date: {sum(1 for i in prices['data'] if i['attributes'].get('startDate'))}")
    availability = call("GET", f"/subscriptions/{plan['id']}/subscriptionAvailability", allow=(404,)).get("data")
    if availability:
        territories = call("GET", f"/subscriptionAvailabilities/{availability['id']}/availableTerritories?limit=200")
        print(f"    available in {len(territories['data'])} territories"
              f"{'+' if territories.get('links', {}).get('next') else ''}")
    else:
        print("    availability: none")
    a = plan["attributes"]
    print(f"    period {a.get('subscriptionPeriod')}, level {a.get('groupLevel')}, "
          f"review note {'yes' if a.get('reviewNote') else 'no'}, family sharable {a.get('familySharable')}")
    for localization in call("GET", f"/subscriptionGroups/{group['id']}/subscriptionGroupLocalizations?limit=50")["data"]:
        a = localization["attributes"]
        if a.get("state") != "APPROVED":
            print(f"    group localization {a['locale']}: {a.get('state')}, name {a.get('name')!r}")


def main(submit):
    problems = []
    app = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]["id"]

    versions = call("GET", f"/apps/{app}/appStoreVersions?filter[platform]=IOS&filter[versionString]={VERSION}")["data"]
    if not versions:
        sys.exit(f"No App Store version {VERSION}; run 'iOS App Store page' first.")
    version = versions[0]
    state = version["attributes"].get("appStoreState")
    print(f"Version {VERSION}: {state}")

    # The build: the newest processed one of 1.0.0.
    builds = call("GET", f"/builds?filter[app]={app}&filter[preReleaseVersion.version]={VERSION}"
                         "&filter[processingState]=VALID&sort=-uploadedDate&limit=1")["data"]
    attached = call("GET", f"/appStoreVersions/{version['id']}/build", allow=(404,)).get("data")
    if not builds:
        problems.append(f"no processed {VERSION} build")
    newest = builds[0] if builds else None
    if newest:
        print(f"Newest build: {VERSION} ({newest['attributes']['version']})"
              f"{', usesNonExemptEncryption ' + str(newest['attributes'].get('usesNonExemptEncryption'))}")
        if newest["attributes"].get("usesNonExemptEncryption") is None:
            problems.append("export compliance not answered for the build")
    print("Attached build: " + (attached["attributes"]["version"] if attached else "none"))

    # Screenshots and text per language.
    localizations = call("GET", f"/appStoreVersions/{version['id']}/appStoreVersionLocalizations?limit=50")["data"]
    for localization in localizations:
        locale = localization["attributes"]["locale"]
        sets = call("GET", f"/appStoreVersionLocalizations/{localization['id']}/appScreenshotSets"
                           "?include=appScreenshots&limit[appScreenshots]=10")
        shots = next((s for s in sets["data"] if s["attributes"]["screenshotDisplayType"] == SCREENSHOTS), None)
        count = len(shots["relationships"]["appScreenshots"]["data"]) if shots else 0
        failed = [i for i in sets.get("included", []) if i["type"] == "appScreenshots"
                  and (i["attributes"].get("assetDeliveryState") or {}).get("state") == "FAILED"]
        print(f"  {locale}: {count} screenshots{', ' + str(len(failed)) + ' failed' if failed else ''}")
        if count == 0 or failed:
            problems.append(f"screenshots for {locale}")
        if not localization["attributes"].get("description"):
            problems.append(f"description for {locale}")

    # Subscriptions.
    plans = []
    for group in call("GET", f"/apps/{app}/subscriptionGroups?limit=50")["data"]:
        for plan in call("GET", f"/subscriptionGroups/{group['id']}/subscriptions?limit=50")["data"]:
            if plan["attributes"]["productId"] in PRODUCTS:
                plans.append(plan)
                shot = call("GET", f"/subscriptions/{plan['id']}/appStoreReviewScreenshot", allow=(404,)).get("data")
                print(f"Subscription {plan['attributes']['name']}: {plan['attributes'].get('state')}, "
                      f"review screenshot {'yes' if shot else 'no'}")
                if plan["attributes"].get("state") == "MISSING_METADATA":
                    problems.append(f"subscription {plan['attributes']['name']} is missing metadata")
                    explain(plan, shot, group)
    if len(plans) != len(PRODUCTS):
        problems.append("a subscription is missing")

    if problems:
        print("Not ready: " + "; ".join(problems))
        if submit:
            sys.exit("Nothing was submitted.")
        return
    print("Ready for review. (App Privacy and the agreements can't be read through the API; check them by hand.)")
    if not submit:
        print("Check only; nothing was changed.")
        return

    if not attached or attached["id"] != newest["id"]:
        call("PATCH", f"/appStoreVersions/{version['id']}/relationships/build",
             {"data": {"type": "builds", "id": newest["id"]}})
        print(f"Attached build {newest['attributes']['version']}.")

    for plan in plans:
        if plan["attributes"].get("state") != "READY_TO_SUBMIT":
            continue
        result = call("POST", "/subscriptionSubmissions", {"data": {"type": "subscriptionSubmissions",
                      "relationships": {"subscription": {"data": {"type": "subscriptions", "id": plan["id"]}}}}},
                      allow=(409, 422))
        print(f"Subscription {plan['attributes']['name']}: "
              + ("added to the review" if "error" not in result else "not added: " + result["detail"]))

    open_ones = call("GET", f"/reviewSubmissions?filter[app]={app}&filter[platform]=IOS"
                            "&filter[state]=READY_FOR_REVIEW&limit=5")["data"]
    review = open_ones[0] if open_ones else call("POST", "/reviewSubmissions", {"data": {"type": "reviewSubmissions",
             "attributes": {"platform": "IOS"}, "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})["data"]
    item = call("POST", "/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
                "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": review["id"]}},
                "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}}, allow=(409,))
    if "error" in item:
        print("The version was already in the review submission.")
    # The first subscriptions go to review together with their group's version.
    for group in call("GET", f"/apps/{app}/subscriptionGroups?limit=50")["data"]:
        for group_version in call("GET", f"/subscriptionGroups/{group['id']}/versions?limit=10")["data"]:
            if group_version["attributes"].get("state") != "PREPARE_FOR_SUBMISSION":
                continue
            result = call("POST", "/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
                          "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": review["id"]}},
                          "subscriptionGroupVersion": {"data": {"type": "subscriptionGroupVersions",
                                                                "id": group_version["id"]}}}}}, allow=(409, 422))
            if "error" in result and "already" not in result["detail"].lower():
                sys.exit(f"Could not add the subscription group '{group['attributes']['referenceName']}' to the review; "
                         "nothing was submitted: " + result["detail"])
            print(f"Subscription group '{group['attributes']['referenceName']}' added to the review.")
    done = call("PATCH", f"/reviewSubmissions/{review['id']}", {"data": {"type": "reviewSubmissions",
                "id": review["id"], "attributes": {"submitted": True}}})["data"]
    print(f"Submitted for App Review: {done['attributes'].get('state')}. Apple emails when the review starts and ends; "
          "with manual release, the app goes live only when you press Release in App Store Connect.")


if __name__ == "__main__":
    main("--submit" in sys.argv[1:])
