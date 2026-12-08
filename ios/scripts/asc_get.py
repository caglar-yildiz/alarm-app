#!/usr/bin/env python3
"""Prints App Store Connect API answers for read-only GET paths, to look into a problem.

    asc_get.py PATH [PATH ...]

Each PATH is relative to the API root (e.g. /apps?filter[bundleId]=com.caglaryildiz.alarm); "{app}" is
replaced with BENG's app id. Only GET requests are made. Needs ASC_KEY_ID, ASC_ISSUER_ID and ASC_KEY_P8.
"""
import json, sys, urllib.error, urllib.request

from signing import API, token

BUNDLE_ID = "com.caglaryildiz.alarm"


def get(path):
    request = urllib.request.Request(API.replace("/v1", "") + path if path.startswith(("/v1/", "/v2/", "/v3/")) else API + path,
                                     headers={"Authorization": "Bearer " + token()})
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()[:2000]


if __name__ == "__main__":
    _, apps = get(f"/apps?filter[bundleId]={BUNDLE_ID}")
    app = apps["data"][0]["id"]
    for path in sys.argv[1:]:
        path = path.replace("{app}", app)
        status, body = get(path)
        print(f"===== GET {path} -> {status}")
        print(json.dumps(body, indent=1, ensure_ascii=False)[:12000] if not isinstance(body, str) else body)
