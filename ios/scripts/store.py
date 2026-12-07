#!/usr/bin/env python3
"""Fills in BENG's App Store page through the App Store Connect API, from the files in app-store/.

    store.py

- App information: categories, content rights, and per language the name, subtitle and privacy policy URL.
- Age rating: every question answered "none" / "no" (see app-store/connect-answers.md, section 3).
- The version being prepared (1.0.0): copyright, manual release, and per language the description,
  keywords, promotional text and support URL from app-store/store-listing.md.
- App Review information: contact (from the ASC_CONTACT_* secrets) and the review notes.

Safe to run again: existing entries are updated, missing ones created. Pricing, availability,
subscriptions and screenshots are separate steps. Needs ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 and
ASC_CONTACT_NAME, ASC_CONTACT_EMAIL, ASC_CONTACT_PHONE, like testers.py.
"""
import json, os, re, sys, urllib.error, urllib.request

from signing import API, token

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUNDLE_ID = "com.caglaryildiz.alarm"
VERSION = "1.0.0"
PRIVACY = "https://caglar-yildiz.github.io/alarm-app/"
SUPPORT = "https://github.com/caglar-yildiz/alarm-app/issues"
PRIMARY_CATEGORY, SECONDARY_CATEGORY = "UTILITIES", "PRODUCTIVITY"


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


def listing():
    """Per locale: name, subtitle, promotional text, keywords and description from store-listing.md."""
    text = open(os.path.join(ROOT, "app-store", "store-listing.md"), encoding="utf-8").read()
    result = {}
    for section in text.split("\n## ")[1:]:
        locale = section.split(":")[0].strip()
        field = lambda name: re.search(rf"\*\*{name}:\*\* (.*)", section).group(1).strip()
        description = section.split("**Description:**\n")[1].split("\n---")[0].strip()
        result[locale] = {"name": field("Name"), "subtitle": field("Subtitle"),
                          "promotionalText": field("Promotional text"), "keywords": field("Keywords"),
                          "description": description}
    return result


def upsert(kind, existing, locale, attributes, parent_type, parent_id, parent_key):
    """Updates the localization for [locale] if it exists, or creates it."""
    current = next((item for item in existing if item["attributes"]["locale"] == locale), None)
    if current:
        call("PATCH", f"/{kind}/{current['id']}", {"data": {"type": kind, "id": current["id"], "attributes": attributes}})
    else:
        call("POST", f"/{kind}", {"data": {"type": kind, "attributes": {"locale": locale, **attributes},
             "relationships": {parent_key: {"data": {"type": parent_type, "id": parent_id}}}}})


def patch_dropping_unknown(kind, item_id, attributes):
    """PATCHes [attributes], leaving out any the API says it doesn't know (Apple renames rating questions)."""
    attributes = dict(attributes)
    for _ in range(len(attributes) + 10):
        result = call("PATCH", f"/{kind}/{item_id}", {"data": {"type": kind, "id": item_id, "attributes": attributes}},
                      allow=(409, 422))
        if "error" not in result:
            return attributes
        named = set(re.findall(r'"/data/attributes/(\w+)"', result["detail"]))
        unknown = named & set(attributes)
        required = named - set(attributes) if "ATTRIBUTE.REQUIRED" in result["detail"] else set()
        if not unknown and not required:
            sys.exit(f"PATCH /{kind}/{item_id} answered {result['error']}: {result['detail']}")
        for name in unknown:
            print(f"  The API doesn't take '{name}' here; leaving it out.")
            attributes.pop(name)
        for name in required:
            # A newer yes/no question; none of them applies to BENG.
            print(f"  The API also asks '{name}'; answering no.")
            attributes[name] = False
    sys.exit(f"PATCH /{kind}/{item_id} kept failing.")


def main():
    texts = listing()
    app = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]["id"]

    # App information (the one still being edited).
    infos = call("GET", f"/apps/{app}/appInfos")["data"]
    info = next((i for i in infos if i["attributes"].get("appStoreState") != "READY_FOR_SALE"
                 and i["attributes"].get("state") != "READY_FOR_DISTRIBUTION"), infos[0])
    call("PATCH", f"/appInfos/{info['id']}", {"data": {"type": "appInfos", "id": info["id"], "relationships": {
        "primaryCategory": {"data": {"type": "appCategories", "id": PRIMARY_CATEGORY}},
        "secondaryCategory": {"data": {"type": "appCategories", "id": SECONDARY_CATEGORY}}}}})
    print(f"Categories: {PRIMARY_CATEGORY}, {SECONDARY_CATEGORY}")
    call("PATCH", f"/apps/{app}", {"data": {"type": "apps", "id": app,
         "attributes": {"contentRightsDeclaration": "USES_THIRD_PARTY_CONTENT"}}})
    print("Content rights: uses third-party content (MET Norway weather, Nager.Date holidays), with the rights to show it")

    existing = call("GET", f"/appInfos/{info['id']}/appInfoLocalizations?limit=50")["data"]
    for locale, text in texts.items():
        upsert("appInfoLocalizations", existing, locale,
               {"name": text["name"], "subtitle": text["subtitle"], "privacyPolicyUrl": PRIVACY},
               "appInfos", info["id"], "appInfo")
    print(f"Name, subtitle and privacy policy in {len(texts)} languages")

    # Age rating: nothing in BENG raises it, so 4+.
    rating = call("GET", f"/appInfos/{info['id']}/ageRatingDeclaration")["data"]
    none = "NONE"
    taken = patch_dropping_unknown("ageRatingDeclarations", rating["id"], {
        "alcoholTobaccoOrDrugUseOrReferences": none, "contests": none, "gamblingSimulated": none,
        "gunsOrOtherWeapons": none, "horrorOrFearThemes": none, "matureOrSuggestiveThemes": none,
        "medicalOrTreatmentInformation": none, "profanityOrCrudeHumor": none,
        "sexualContentGraphicAndNudity": none, "sexualContentOrNudity": none,
        "violenceCartoonOrFantasy": none, "violenceRealistic": none,
        "violenceRealisticProlongedGraphicOrSadistic": none,
        "gambling": False, "lootBox": False, "unrestrictedWebAccess": False, "advertising": False,
        "ageAssurance": False, "healthOrWellnessTopics": False, "messagingAndChat": False,
        "parentalControls": False, "userGeneratedContent": False, "socialMedia": False})
    print(f"Age rating: {len(taken)} questions answered none/no")

    # The version being prepared.
    versions = call("GET", f"/apps/{app}/appStoreVersions?filter[platform]=IOS&limit=10")["data"]
    editable = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")
    version = next((v for v in versions if v["attributes"].get("appStoreState") in editable
                    or v["attributes"].get("appVersionState") in editable), None)
    if version is None:
        version = call("POST", "/appStoreVersions", {"data": {"type": "appStoreVersions",
                       "attributes": {"platform": "IOS", "versionString": VERSION},
                       "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})["data"]
    call("PATCH", f"/appStoreVersions/{version['id']}", {"data": {"type": "appStoreVersions", "id": version["id"],
         "attributes": {"versionString": VERSION, "copyright": "2026 " + os.environ["ASC_CONTACT_NAME"].strip(),
                        "releaseType": "MANUAL"}}})
    print(f"Version {VERSION}: copyright set, released manually after approval")

    existing = call("GET", f"/appStoreVersions/{version['id']}/appStoreVersionLocalizations?limit=50")["data"]
    for locale, text in texts.items():
        upsert("appStoreVersionLocalizations", existing, locale,
               {"description": text["description"], "keywords": text["keywords"],
                "promotionalText": text["promotionalText"], "supportUrl": SUPPORT},
               "appStoreVersions", version["id"], "appStoreVersion")
    print(f"Description, keywords, promotional text and support URL in {len(texts)} languages")

    # App Review information.
    notes = open(os.path.join(ROOT, "app-store", "connect-answers.md"), encoding="utf-8").read()
    notes = notes.split("- Notes:\n\n```\n")[1].split("\n```")[0].strip()
    first, _, last = os.environ["ASC_CONTACT_NAME"].strip().partition(" ")
    review = {"contactFirstName": first, "contactLastName": last or first,
              "contactEmail": os.environ["ASC_CONTACT_EMAIL"].strip(),
              "contactPhone": os.environ["ASC_CONTACT_PHONE"].strip(),
              "demoAccountRequired": False, "notes": notes}
    detail = call("GET", f"/appStoreVersions/{version['id']}/appStoreReviewDetail", allow=(404,)).get("data")
    if detail:
        call("PATCH", f"/appStoreReviewDetails/{detail['id']}",
             {"data": {"type": "appStoreReviewDetails", "id": detail["id"], "attributes": review}})
    else:
        call("POST", "/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": review,
             "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})
    print("App Review contact and notes filled in")

    print("Done. Still to do in App Store Connect by hand: App Privacy ('Data Not Collected').")


if __name__ == "__main__":
    for name in ("ASC_CONTACT_NAME", "ASC_CONTACT_EMAIL", "ASC_CONTACT_PHONE"):
        if not os.environ.get(name, "").strip():
            sys.exit(f"Missing the {name} secret in the app-store-signing environment.")
    main()
