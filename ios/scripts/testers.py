#!/usr/bin/env python3
"""Opens the newest TestFlight build of BENG to friends through a public link, via the App Store Connect API.

    testers.py

Creates (or reuses) the external tester group "Friends" with a public link, adds the newest processed
build to it, fills in the test information Apple asks for, and sends the build to Beta App Review
(only once per build). Safe to run again: whatever is already there is left as it is.

Needs ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 (as for signing.py), and the contact details App Review
asks for: ASC_CONTACT_NAME ("First Last"), ASC_CONTACT_EMAIL (also used as the feedback address) and
ASC_CONTACT_PHONE (with country code, e.g. +90...). They stay in GitHub secrets, not in this file.
"""
import json, os, sys, time, urllib.error, urllib.request

from signing import API, token

BUNDLE_ID = "com.caglaryildiz.alarm"
GROUP = "Friends"
PUBLIC_LINK_LIMIT = 200
PRIVACY = "https://caglar-yildiz.github.io/alarm-app/"
DESCRIPTION = ("BENG is an alarm clock that makes sure you get up: turn an alarm off by solving a mission, "
               "and a wake check rings again if you fall back asleep.")
WHAT_TO_TEST = ("Set an alarm two minutes ahead with the Math mission, then turn it off from the lock screen "
                "with the mission button. Stopping it without the mission should ring again a minute later.")
REVIEW_NOTES = ("No account is needed. Please allow alarms when asked on first launch; alarms are scheduled with "
                "AlarmKit. Background audio is used only while a ringing alarm's mission screen is open.")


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
        detail = error.read().decode()[:1500]
        if error.code in allow:
            return {"error": error.code, "detail": detail}
        sys.exit(f"{method} {path} answered {error.code}: {detail}")


def main():
    for name in ("ASC_CONTACT_NAME", "ASC_CONTACT_EMAIL", "ASC_CONTACT_PHONE"):
        if not os.environ.get(name, "").strip():
            sys.exit(f"Missing the {name} secret in the app-store-signing environment.")
    first, _, last = os.environ["ASC_CONTACT_NAME"].strip().partition(" ")
    email = os.environ["ASC_CONTACT_EMAIL"].strip()
    phone = os.environ["ASC_CONTACT_PHONE"].strip()

    apps = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"]
    if not apps:
        sys.exit(f"No app with bundle id {BUNDLE_ID} in App Store Connect.")
    app = apps[0]["id"]

    builds = call("GET", f"/builds?filter[app]={app}&filter[processingState]=VALID&sort=-uploadedDate&limit=1"
                         "&include=preReleaseVersion")
    if not builds["data"]:
        sys.exit("No processed build yet. Wait until the build shows as ready in TestFlight, then run this again.")
    build = builds["data"][0]
    version = next((i["attributes"]["version"] for i in builds.get("included", []) if i["type"] == "preReleaseVersions"), "?")
    print(f"Newest build: {version} ({build['attributes']['version']})")

    # Test information for the app (shown to testers) and the contact for Beta App Review.
    localizations = call("GET", f"/apps/{app}/betaAppLocalizations")["data"]
    info = {"description": DESCRIPTION, "feedbackEmail": email, "privacyPolicyUrl": PRIVACY}
    english = next((l for l in localizations if l["attributes"]["locale"] == "en-US"), None)
    if english:
        call("PATCH", f"/betaAppLocalizations/{english['id']}",
             {"data": {"type": "betaAppLocalizations", "id": english["id"], "attributes": info}})
    else:
        call("POST", "/betaAppLocalizations", {"data": {"type": "betaAppLocalizations",
             "attributes": {"locale": "en-US", **info},
             "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})
    print("Test information filled in.")

    detail = call("GET", f"/apps/{app}/betaAppReviewDetail")["data"]
    call("PATCH", f"/betaAppReviewDetails/{detail['id']}", {"data": {"type": "betaAppReviewDetails", "id": detail["id"],
         "attributes": {"contactFirstName": first, "contactLastName": last or first, "contactEmail": email,
                        "contactPhone": phone, "demoAccountRequired": False, "notes": REVIEW_NOTES}}})
    print("Beta App Review contact filled in.")

    # What to test, for this build.
    build_localizations = call("GET", f"/builds/{build['id']}/betaBuildLocalizations")["data"]
    english = next((l for l in build_localizations if l["attributes"]["locale"] == "en-US"), None)
    if english:
        call("PATCH", f"/betaBuildLocalizations/{english['id']}",
             {"data": {"type": "betaBuildLocalizations", "id": english["id"], "attributes": {"whatsNew": WHAT_TO_TEST}}})
    else:
        call("POST", "/betaBuildLocalizations", {"data": {"type": "betaBuildLocalizations",
             "attributes": {"locale": "en-US", "whatsNew": WHAT_TO_TEST},
             "relationships": {"build": {"data": {"type": "builds", "id": build["id"]}}}}})
    print("What to Test filled in.")

    # The external group with its public link.
    groups = call("GET", f"/apps/{app}/betaGroups?limit=200")["data"]
    group = next((g for g in groups if g["attributes"]["name"] == GROUP and not g["attributes"].get("isInternalGroup")), None)
    if group is None:
        group = call("POST", "/betaGroups", {"data": {"type": "betaGroups",
                     "attributes": {"name": GROUP, "publicLinkEnabled": True, "publicLinkLimitEnabled": True,
                                    "publicLinkLimit": PUBLIC_LINK_LIMIT, "feedbackEnabled": True},
                     "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})["data"]
        print(f"Created the external group '{GROUP}'.")
    elif not group["attributes"].get("publicLinkEnabled"):
        group = call("PATCH", f"/betaGroups/{group['id']}", {"data": {"type": "betaGroups", "id": group["id"],
                     "attributes": {"publicLinkEnabled": True, "publicLinkLimitEnabled": True,
                                    "publicLinkLimit": PUBLIC_LINK_LIMIT}}})["data"]
    call("POST", f"/betaGroups/{group['id']}/relationships/builds",
         {"data": [{"type": "builds", "id": build["id"]}]}, allow=(409,))
    print(f"Build added to '{GROUP}'.")

    # What Apple thinks of the build, so a refused submission can be explained.
    attributes = build["attributes"]
    beta = call("GET", f"/builds/{build['id']}/buildBetaDetail", allow=(404,)).get("data") or {}
    print(f"Build state: processing {attributes.get('processingState')}, expired {attributes.get('expired')}, "
          f"usesNonExemptEncryption {attributes.get('usesNonExemptEncryption')}, "
          f"external {beta.get('attributes', {}).get('externalBuildState')}")
    if attributes.get("usesNonExemptEncryption") is None:
        # Export compliance not answered yet; the app uses only HTTPS (ITSAppUsesNonExemptEncryption is false).
        call("PATCH", f"/builds/{build['id']}", {"data": {"type": "builds", "id": build["id"],
             "attributes": {"usesNonExemptEncryption": False}}})
        print("Export compliance answered: no non-exempt encryption.")

    # Beta App Review, once per build. Apple sometimes answers 422 "try again later" right after the
    # build joins a group, so try a few times.
    submission = call("GET", f"/builds/{build['id']}/betaAppReviewSubmission", allow=(404,))
    if submission.get("data"):
        print("Already sent to Beta App Review: " + submission["data"]["attributes"].get("betaReviewState", "?"))
    else:
        for attempt in range(1, 5):
            result = call("POST", "/betaAppReviewSubmissions", {"data": {"type": "betaAppReviewSubmissions",
                          "relationships": {"build": {"data": {"type": "builds", "id": build["id"]}}}}}, allow=(409, 422))
            if "error" not in result:
                print("Sent to Beta App Review: " + result["data"]["attributes"].get("betaReviewState", "?"))
                break
            print(f"Attempt {attempt}: Beta App Review did not take the build: " + result["detail"])
            time.sleep(45)
        else:
            sys.exit("Beta App Review kept refusing the build; see the answers above.")

    print(f"Done. The public link is in App Store Connect: TestFlight > {GROUP} > Public Link. "
          "It works once Beta App Review has approved the build (usually within a day).")


if __name__ == "__main__":
    main()
