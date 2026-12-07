#!/usr/bin/env python3
"""Uploads BENG's App Store screenshots and the subscriptions' review screenshot through the API.

    screenshots.py SHOTS_DIR

SHOTS_DIR holds one folder per app language (en, tr, de, ...) with the screenshots in the order they
should appear (01-alarms.png, 02-ring.png, ...), and review.png, the Premium screen for App Review.
They are the 6.9" iPhone size (1320 x 2868), which App Store Connect scales for the smaller iPhones.
For each language the version's screenshot set is replaced as a whole, so the run can be repeated.

Needs ASC_KEY_ID, ASC_ISSUER_ID and ASC_KEY_P8.
"""
import hashlib, json, os, sys, urllib.error, urllib.request

from signing import API, token

BUNDLE_ID = "com.caglaryildiz.alarm"
DISPLAY = "APP_IPHONE_67"  # the 6.9" / 6.7" iPhone set
LOCALES = {"en": "en-US", "tr": "tr", "de": "de-DE", "fr": "fr-FR", "es": "es-MX", "it": "it", "pt-BR": "pt-BR",
           "nl": "nl-NL", "ja": "ja", "ko": "ko", "zh-Hant": "zh-Hant", "ar": "ar-SA", "th": "th", "id": "id"}
PRODUCTS = ("com.caglaryildiz.alarm.premium.yearly", "com.caglaryildiz.alarm.premium.monthly")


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


def upload(kind, relationship, parent_type, parent_id, path):
    """Reserves an upload for the file, sends its bytes where Apple says, and marks it uploaded."""
    data = open(path, "rb").read()
    reserved = call("POST", f"/{kind}", {"data": {"type": kind,
                    "attributes": {"fileName": os.path.basename(path), "fileSize": len(data)},
                    "relationships": {relationship: {"data": {"type": parent_type, "id": parent_id}}}}})["data"]
    for operation in reserved["attributes"]["uploadOperations"]:
        part = data[operation["offset"]:operation["offset"] + operation["length"]]
        headers = {h["name"]: h["value"] for h in operation.get("requestHeaders", [])}
        request = urllib.request.Request(operation["url"], method=operation["method"], data=part, headers=headers)
        with urllib.request.urlopen(request) as response:
            response.read()
    call("PATCH", f"/{kind}/{reserved['id']}", {"data": {"type": kind, "id": reserved["id"],
         "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})


def main(shots):
    app = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]["id"]
    versions = call("GET", f"/apps/{app}/appStoreVersions?filter[platform]=IOS&limit=10")["data"]
    version = next(v for v in versions if v["attributes"].get("appStoreState") in
                   ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED"))
    localizations = call("GET", f"/appStoreVersions/{version['id']}/appStoreVersionLocalizations?limit=50")["data"]
    by_locale = {l["attributes"]["locale"]: l["id"] for l in localizations}

    for language, locale in LOCALES.items():
        folder = os.path.join(shots, language)
        files = sorted(f for f in os.listdir(folder) if f[:2].isdigit() and f.endswith(".png")) if os.path.isdir(folder) else []
        if not files or locale not in by_locale:
            print(f"{locale}: skipped ({'no screenshots' if not files else 'no localization; run iOS App Store page first'})")
            continue
        sets = call("GET", f"/appStoreVersionLocalizations/{by_locale[locale]}/appScreenshotSets")["data"]
        screenshot_set = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == DISPLAY), None)
        if screenshot_set is None:
            screenshot_set = call("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets",
                                  "attributes": {"screenshotDisplayType": DISPLAY}, "relationships": {
                                      "appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations",
                                                                               "id": by_locale[locale]}}}}})["data"]
        for old in call("GET", f"/appScreenshotSets/{screenshot_set['id']}/appScreenshots?limit=50")["data"]:
            call("DELETE", f"/appScreenshots/{old['id']}")
        for name in files:
            upload("appScreenshots", "appScreenshotSet", "appScreenshotSets", screenshot_set["id"], os.path.join(folder, name))
        print(f"{locale}: {len(files)} screenshots")

    review = os.path.join(shots, "review.png")
    if os.path.exists(review):
        groups = call("GET", f"/apps/{app}/subscriptionGroups?limit=50")["data"]
        for group in groups:
            for plan in call("GET", f"/subscriptionGroups/{group['id']}/subscriptions?limit=50")["data"]:
                if plan["attributes"]["productId"] not in PRODUCTS:
                    continue
                old = call("GET", f"/subscriptions/{plan['id']}/appStoreReviewScreenshot", allow=(404,)).get("data")
                if old:
                    call("DELETE", f"/subscriptionAppStoreReviewScreenshots/{old['id']}")
                upload("subscriptionAppStoreReviewScreenshots", "subscription", "subscriptions", plan["id"], review)
                print(f"{plan['attributes']['name']}: review screenshot")
    print("Done. App Store Connect checks each upload; one it can't use shows as failed on the version page.")


if __name__ == "__main__":
    main(sys.argv[1])
