"""Live check of every source against harmless public targets. Uses a running app; needs internet.

    python scripts/smoke.py [http://127.0.0.1:8088]

Creates one case, prints what each source did, then deletes the case. Standard library only.
"""
import json
import sys
import time
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8088").rstrip("/")
TARGETS = [("domain", "python.org"), ("ip", "8.8.8.8"), ("ip", "2001:4860:4860::8888"), ("email", "test@example.com"),
           ("username", "octocat"), ("company", "Apple Inc."), ("cve", "CVE-2021-44228"),
           ("hash", "44d88612fea8a8f36de82e1278abb02f"), ("aircraft", "N628TS"),
           ("crypto", "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"), ("asn", "AS15169"), ("phone", "+12025550143"), ("vin", "1HGCM82633A004352"), ("mac", "FC:FB:FB:01:FA:21"),
           ("place", "48.8584, 2.2945"), ("crypto", "0xd8da6bf26964af9d7eed9e03e53415d37aa96045")]


def call(method, path, body=None):
    req = urllib.request.Request(BASE + "/api" + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.load(res)


def main():
    failed = 0
    case = call("POST", "/cases", {"name": "Smoke test", "purpose": "Check that every source answers", "basis": "public test targets",
                                   "scope": "", "confirmed": True})["id"]
    try:
        pending = {call("POST", f"/cases/{case}/lookups", {"target": t, "type": k})["id"]: (k, t) for k, t in TARGETS}
        while pending:
            for lookup_id in list(pending):
                r = call("GET", f"/lookups/{lookup_id}")
                if r["state"] == "running":
                    continue
                kind, target = pending.pop(lookup_id)
                counts = {s: sum(c["status"] == s for c in r["claims"]) for s in ("CONFLICT", "CORROBORATED", "AUTHORITATIVE", "LEAD")}
                print(f"\n{kind}: {target}  {counts}")
                for x in r["runs"]:
                    failed += x["status"] in ("failed", "partial")
                    print(f"  {x['status']:<14}{x['source']:<28}{x['seconds']:>6.1f}s  {x['message']}")
                for c in r["claims"]:
                    if c["status"] in ("CONFLICT", "CORROBORATED") and c["claim"] != "Subdomain":
                        print(f"    {c['status']:<13}{c['claim']}: {c['value'][:60]}  [{', '.join(c['origins'])}]")
            time.sleep(1)
        for path in ("/map/quakes", "/map/events", "/map/disasters", "/map/weather", "/map/aircraft?lat=40.64&lon=-73.78&nm=50"):
            try:
                r = call("GET", path)
                both = sum(len(i["sources"]) > 1 for i in r["items"])
                print(f"\n{path}: {len(r['items'])} items, {both} with more than one source {r['warnings']}")
            except urllib.error.HTTPError as exc:
                failed += 1
                print(f"\n{path}: FAILED {exc.read().decode()}")
        rows = call("POST", "/triage", {"text": "CVE-2021-44228 CVE-2024-3094 CVE-2023-4863"})["rows"]
        print("\ntriage:", [(r["cve"], r["label"], r["cvss"], r["epss"]) for r in rows])
    finally:
        call("DELETE", f"/cases/{case}")
    print(f"\n{failed} source(s) failed or partly failed")


if __name__ == "__main__":
    main()
