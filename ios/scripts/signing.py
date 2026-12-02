#!/usr/bin/env python3
"""Make the App Store signing files for one CI build, through the App Store Connect API.

    signing.py setup OUT_DIR    a new private key, an Apple Distribution certificate and one
                                App Store profile per bundle id, written to OUT_DIR

BENG has two bundle ids that are signed: the app and its widget extension. Both use the App Group
group.com.caglaryildiz.alarm, which has to be ticked on both identifiers on developer.apple.com
(the API cannot do that); the script stops with instructions when a profile lacks it.

No signing key is kept anywhere: each build makes its own certificate, and first revokes the
certificate and profiles an earlier BENG build made (Apple allows only a few distribution
certificates; revoking one does not touch builds already uploaded or on the App Store).
Profiles of other apps on the same team (for example Memo Everything CI) are left alone.
Needs ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 and BUNDLE_IDS (space separated) in the environment,
and the PyJWT and cryptography packages.
"""
import base64, json, os, plistlib, subprocess, sys, time, urllib.error, urllib.request

import jwt

API = "https://api.appstoreconnect.apple.com/v1"
PREFIX = "BENG CI "
APP_GROUP = "group.com.caglaryildiz.alarm"


def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1200,
                       "aud": "appstoreconnect-v1"}, os.environ["ASC_KEY_P8"], algorithm="ES256",
                      headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})


def call(method, path, body=None):
    request = urllib.request.Request(API + path, method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + token(),
                                              "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request) as response:
            text = response.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as error:
        sys.exit(f"{method} {path} answered {error.code}: {error.read().decode()[:1500]}")


def forget_earlier_builds():
    profiles = call("GET", "/profiles?limit=200&include=certificates")
    revoked = set()
    for profile in profiles["data"]:
        if not profile["attributes"]["name"].startswith(PREFIX):
            continue
        certificates = profile.get("relationships", {}).get("certificates", {}).get("data") or []
        call("DELETE", "/profiles/" + profile["id"])
        print("Deleted the earlier build's profile " + profile["attributes"]["name"])
        for certificate in certificates:
            if certificate["id"] in revoked:
                continue
            call("DELETE", "/certificates/" + certificate["id"])
            revoked.add(certificate["id"])
            print("Revoked the earlier build's certificate " + certificate["id"])


def bundle_id(identifier):
    """The App ID for [identifier], registered first if it is missing, with App Groups switched on."""
    found = call("GET", "/bundleIds?filter[identifier]=" + identifier + "&limit=50")["data"]
    found = [b for b in found if b["attributes"]["identifier"] == identifier]
    if found:
        record = found[0]
    else:
        name = "BENG" if identifier.count(".") == 2 else "BENG " + identifier.rsplit(".", 1)[-1]
        record = call("POST", "/bundleIds", {"data": {"type": "bundleIds", "attributes": {
            "identifier": identifier, "name": name, "platform": "IOS"}}})["data"]
        print(f"Registered the App ID {identifier}.")
    present = {c["attributes"]["capabilityType"]
               for c in call("GET", f"/bundleIds/{record['id']}/bundleIdCapabilities")["data"]}
    if "APP_GROUPS" not in present:
        call("POST", "/bundleIdCapabilities", {"data": {"type": "bundleIdCapabilities",
            "attributes": {"capabilityType": "APP_GROUPS"},
            "relationships": {"bundleId": {"data": {"type": "bundleIds", "id": record["id"]}}}}})
        print(f"Turned on App Groups for {identifier}.")
    return record


def check_app_group(identifier, path):
    """A profile carries the App Group only when it is ticked on the identifier; signing fails without it."""
    with open(path, "rb") as f:
        data = f.read()
    plist = plistlib.loads(data[data.index(b"<?xml"):data.index(b"</plist>") + len(b"</plist>")])
    groups = plist.get("Entitlements", {}).get("com.apple.security.application-groups", [])
    if APP_GROUP not in groups:
        sys.exit(f"The App Group {APP_GROUP} is not assigned to {identifier}.\n"
                 f"developer.apple.com → Certificates, Identifiers & Profiles → Identifiers → {identifier} → "
                 f"App Groups → Configure → tick {APP_GROUP} → Continue → Save. "
                 f"(Create the group first under Identifiers → App Groups if it is not there.) Then run this workflow again.")


def setup(out):
    os.makedirs(out, exist_ok=True)
    forget_earlier_builds()
    records = {identifier: bundle_id(identifier) for identifier in os.environ["BUNDLE_IDS"].split()}
    key, csr = f"{out}/key.pem", f"{out}/request.csr"
    subprocess.run(["/usr/bin/openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes", "-keyout", key,
                    "-out", csr, "-subj", "/CN=BENG CI/C=TR"], check=True, capture_output=True)
    with open(csr) as f:
        certificate = call("POST", "/certificates", {"data": {"type": "certificates", "attributes": {
            "certificateType": "DISTRIBUTION", "csrContent": f.read()}}})["data"]
    with open(f"{out}/certificate.cer", "wb") as f:
        f.write(base64.b64decode(certificate["attributes"]["certificateContent"]))
    stamp = int(time.time())
    for identifier, record in records.items():
        name = f"{PREFIX}{identifier} {stamp}"
        profile = call("POST", "/profiles", {"data": {"type": "profiles",
            "attributes": {"name": name, "profileType": "IOS_APP_STORE"},
            "relationships": {"bundleId": {"data": {"type": "bundleIds", "id": record["id"]}},
                              "certificates": {"data": [{"type": "certificates", "id": certificate["id"]}]}}}})["data"]
        path = f"{out}/{identifier}.mobileprovision"
        with open(path, "wb") as f:
            f.write(base64.b64decode(profile["attributes"]["profileContent"]))
        check_app_group(identifier, path)
        print(f"Made profile '{name}'.")
    print(f"Made certificate {certificate['id']}.")


if __name__ == "__main__":
    {"setup": setup}[sys.argv[1]](sys.argv[2])
