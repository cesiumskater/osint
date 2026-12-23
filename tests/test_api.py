"""API and source-parsing tests against canned responses. No network."""
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from app import config, main, net

CASE = {"name": "Test", "purpose": "Check my own test domain", "basis": "own domain", "scope": "example.com", "confirmed": True}


def dns(*answers):
    return {"Status": 0, "Answer": [{"type": t, "data": d} for t, d in answers]}


def fake(request: httpx.Request) -> httpx.Response:
    url, host, p = str(request.url), request.url.host, request.url.params
    if host in ("dns.google", "cloudflare-dns.com"):
        table = {"A": dns((1, "93.184.216.34")), "NS": dns((2, "ns1.example.net.")), "MX": dns((15, "0 ."))}
        return httpx.Response(200, json=table.get(p["type"], dns()))
    if host == "rdap.org":
        return httpx.Response(200, json={"events": [{"eventAction": "registration", "eventDate": "1995-08-14T04:00:00Z"}],
                                         "nameservers": [{"ldhName": "NS1.EXAMPLE.NET"}], "entities": []})
    if host == "crt.sh":
        return httpx.Response(200, json=[{"not_before": "2020-01-01T00:00:00", "name_value": "*.example.com\nwww.example.com"}])
    if host == "api.certspotter.com":
        return httpx.Response(200, json=[{"dns_names": ["www.example.com"], "issuer": {"friendly_name": "Test CA"}}])
    if host == "api.hackertarget.com":
        return httpx.Response(200, text="www.example.com,93.184.216.34\nevil-example.com,1.1.1.1")
    if host == "urlscan.io":
        return httpx.Response(429)
    if host == "web.archive.org":
        return httpx.Response(200, text="<html>busy</html>")
    if host == "www.virustotal.com":
        assert request.headers["x-apikey"] == "vt-secret"
        return httpx.Response(401, text="bad key vt-secret")
    if host == "firms.modaps.eosdis.nasa.gov":
        return httpx.Response(500)
    return httpx.Response(404, text=url)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    for name in config.KEYS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(net, "feeds", net.FeedCache())
    real = net.make_client
    monkeypatch.setattr(net, "make_client", lambda: real(httpx.MockTransport(fake)))
    with TestClient(main.app, base_url="http://localhost") as c:
        yield c


def look(client, case_id, **body):
    r = client.post(f"/api/cases/{case_id}/lookups", json=body)
    assert r.status_code == 202, r.text
    for _ in range(200):
        res = client.get(f"/api/lookups/{r.json()['id']}").json()
        if res["state"] != "running":
            return res
        time.sleep(0.02)
    raise AssertionError("lookup did not finish")


def test_domain_lookup_end_to_end(client):
    case = client.post("/api/cases", json=CASE).json()
    res = look(client, case["id"], target="example.com")
    claims = {(c["claim"], c["value"].lower()): c for c in res["claims"]}
    assert claims["Name server", "ns1.example.net"]["status"] == "CORROBORATED"  # registry + DNS zone
    assert claims["Resolves to", "93.184.216.34"]["status"] == "AUTHORITATIVE"   # two resolvers, one zone
    www = claims["Subdomain", "www.example.com"]
    assert www["status"] == "LEAD" and len(www["sources"]) == 3 and www["origins"] == ["Certificate Transparency logs"]
    assert not any("evil" in v for _, v in claims)
    runs = {r["source"]: r for r in res["runs"]}
    assert runs["urlscan.io"]["status"] == "failed" and "rate limited" in runs["urlscan.io"]["message"]
    assert runs["Wayback Machine"]["status"] == "failed"  # an HTML error page is not "nothing found"
    assert runs["AlienVault OTX"]["status"] == "nothing found"
    assert runs["VirusTotal"]["status"] == "skipped"

    ev = res["evidence"][0]
    got = client.get(f"/api/evidence/{ev['id']}")
    assert got.headers["content-type"].startswith("text/plain") and "attachment" in got.headers["content-disposition"]
    assert client.get(f"/api/evidence/{ev['id']}/verify").json()["intact"] is True
    text = client.get(f"/api/cases/{case['id']}/report.md").text
    assert "### Corroborated" in text and "urlscan.io | failed" in text and ev["sha256"] in text
    assert client.get(f"/api/cases/{case['id']}/export.json").json()["lookups"][0]["target"] == "example.com"
    assert client.get("/api/log").json()["check"]["ok"]


def test_keys_never_reach_storage(client, monkeypatch, tmp_path):
    monkeypatch.setenv("VT_API_KEY", "vt-secret")
    case = client.post("/api/cases", json={**CASE, "scope": ""}).json()
    res = look(client, case["id"], target="93.184.216.34")
    runs = {r["source"]: r["status"] for r in res["runs"]}
    assert runs["VirusTotal"] == "failed" and "vt-secret" not in str(res)
    assert config.redact("https://x/?key=vt-secret") == "https://x/?key=[VT_API_KEY]"
    assert b"vt-secret" not in (tmp_path / "workbench.db").read_bytes() + (tmp_path / "workbench.db-wal").read_bytes()


def test_case_needs_purpose_and_confirmation(client):
    assert client.post("/api/cases", json={**CASE, "confirmed": False}).status_code == 422
    assert client.post("/api/cases", json={**CASE, "purpose": "x"}).status_code == 422
    assert client.post("/api/cases", json={**CASE, "purpose": " " * 20}).status_code == 422


def test_out_of_scope_needs_a_reason(client):
    case = client.post("/api/cases", json=CASE).json()
    url = f"/api/cases/{case['id']}/lookups"
    assert client.post(url, json={"target": "other.org"}).status_code == 409
    assert client.post(url, json={"target": "10.0.0.1"}).status_code == 422
    res = look(client, case["id"], target="other.org", justification="Linked by shared name server")
    assert res["in_scope"] == 0
    assert "OUTSIDE SCOPE" in client.get("/api/log").json()["entries"][0]["detail"]


def test_browser_protections(client):
    assert client.post("/api/cases", json=CASE, headers={"Origin": "https://evil.example"}).status_code == 403
    assert client.get("/api/cases", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.get("/api/cases", headers={"Host": "evil.example"}).status_code == 400
    assert client.post("/api/cases", json=CASE, headers={"Origin": "http://localhost"}).status_code == 201
    page = client.get("/")
    assert page.status_code == 200 and "default-src 'self'" in page.headers["content-security-policy"]


def test_delete_case(client):
    case = client.post("/api/cases", json=CASE).json()
    look(client, case["id"], target="example.com")
    assert client.delete(f"/api/cases/{case['id']}").status_code == 200
    assert client.get(f"/api/cases/{case['id']}").status_code == 404
    assert not list(main.app.state.store.evidence_dir.iterdir())
    assert client.get("/api/log").json()["check"]["ok"]


def test_a_new_case_never_gets_the_number_of_a_deleted_one(client):
    first = client.post("/api/cases", json=CASE).json()["id"]
    client.delete(f"/api/cases/{first}")
    second = client.post("/api/cases", json=CASE).json()["id"]
    assert second > first  # or the activity log would show two different cases under one number
    assert {e["action"] for e in client.get(f"/api/log?case_id={second}").json()["entries"]} == {"case opened"}


def test_report_keeps_each_scope_entry_whole(client):
    case = client.post("/api/cases", json={**CASE, "scope": "Example Corp\nexample.com\n"}).json()
    assert "- **Scope:** Example Corp, example.com\n" in client.get(f"/api/cases/{case['id']}/report.md").text


def test_triage_refuses_without_kev(client):
    assert client.post("/api/triage", json={"text": "nothing here"}).status_code == 422
    r = client.post("/api/triage", json={"text": "CVE-2021-44228"})
    assert r.status_code == 502 and "misleading" in r.json()["detail"]


def test_toolbox_and_search(client):
    box = client.get("/api/toolbox").json()
    assert [a["slug"] for a in box["areas"]] == ["osint", "threat-intelligence", "threat-hunting"] and len(box["education"]) == 4
    r = client.post("/api/find", json={"text": "hxxps://evil[.]example[.]com/login"}).json()
    assert r["value"]["value"] == "evil.example.com" and r["tools"][0]["filled"]
    assert client.post("/api/find", json={"text": "is this link safe"}).json()["tools"]
    assert {"RIPEstat", "VirusTotal"} <= {t["name"] for t in client.post("/api/find", json={"text": "1.1.1.1", "type": "ip"}).json()["tools"]}
    assert client.post("/api/find", json={"text": "x", "type": "nope"}).status_code == 422
    assert client.post("/api/find", json={"text": "x" * 301}).status_code == 422
