"""Logic tests. No network."""
import asyncio
import json

import httpx
import pytest

import main as without_docker
from app import __version__, config, feeds, guidance, net, report, triage
from app.corroborate import build_claims
from app.db import Store
from app.targets import TYPES, BadTarget, detect, in_scope, normalise


def ob(value, origin, claim="X", **kw):
    return {"claim": claim, "value": value, "origin": origin, "source": kw.pop("source", origin or "s"),
            "reliability": "B", "note": "", "link": "", "evidence_id": 1, **kw}


def test_same_origin_is_not_corroboration():
    c, = build_claims([ob("a.example.com", "CT logs", source="crt.sh"), ob("A.example.com.", "CT logs", source="Cert Spotter")])
    assert c["status"] == "LEAD" and len(c["sources"]) == 2 and len(c["origins"]) == 1


def test_two_origins_corroborate():
    c, = build_claims([ob("US", "one", single=True), ob("us", "two", single=True)])
    assert (c["status"], c["rating"]) == ("CORROBORATED", "B1")


def test_unknown_origin_never_counts():
    assert build_claims([ob("US", "one"), ob("US", None)])[0]["status"] == "LEAD"
    assert build_claims([ob("US", None, source="a"), ob("US", None, source="b")])[0]["status"] == "LEAD"


def test_conflict_only_for_single_valued_claims():
    assert {c["status"] for c in build_claims([ob("US", "a", single=True), ob("DE", "b", single=True)])} == {"CONFLICT"}
    assert {c["status"] for c in build_claims([ob(80, "a"), ob(443, "a")])} == {"LEAD"}


def test_conflict_beats_corroboration():
    got = build_claims([ob("US", "a", single=True), ob("US", "b", single=True), ob("DE", "c", single=True)])
    assert {c["status"] for c in got} == {"CONFLICT"}


def test_authoritative():
    assert build_claims([ob("x", "registry", authoritative=True)])[0]["status"] == "AUTHORITATIVE"


@pytest.mark.parametrize("text,kind", [
    ("example.com", "domain"), ("https://www.example.co.uk/page?x=1", "domain"), ("8.8.8.8", "ip"), ("2001:4860:4860::8888", "ip"),
    ("a.b+c@example.com", "email"), ("CVE-2021-44228", "cve"), ("d41d8cd98f00b204e9800998ecf8427e", "hash"), ("N628TS", "aircraft"),
    ("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "crypto"), ("0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045", "crypto"),
    ("Apple Inc.", "company"), ("octocat", "username"), ("AS15169", "asn"),
    ("fc:fb:fb:01:fa:21", "mac"), ("+1 202 555 0143", "phone"), ("(202) 555-0143", "phone"), ("48.8584, 2.2945", "place"), ("1HGCM82633A004352", "vin")])
def test_detect(text, kind):
    assert detect(text) == kind
    assert normalise(kind, text)


def test_american_phone_numbers_need_no_country_code():
    assert {normalise("phone", n) for n in ("(202) 555-0143", "202-555-0143", "1.202.555.0143", "+1 202 555 0143")} == {"+12025550143"}


@pytest.mark.parametrize("kind,text", [
    ("ip", "127.0.0.1"), ("ip", "192.168.1.1"), ("ip", "169.254.169.254"), ("domain", "localhost"), ("domain", "printer.local"),
    ("domain", "a b.com"), ("email", "x@localhost"), ("username", "../etc"), ("username", "a/b?c"), ("cve", "CVE-1"),
    ("crypto", "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb"), ("hash", "xyz"), ("company", "x"), ("nope", "x"),
    ("phone", "2025550143"), ("place", "95, 10"), ("vin", "1HGCM82633A00435O"), ("mac", "FC:FB"), ("asn", "ASX")])
def test_rejects(kind, text):
    with pytest.raises(BadTarget):
        normalise(kind, text)


def test_scope():
    scope = "example.com\n203.0.113.0/24\noctocat"
    assert in_scope(scope, "domain", "www.example.com") and in_scope(scope, "email", "a@example.com")
    assert in_scope(scope, "ip", "203.0.113.9") and in_scope(scope, "username", "Octocat")
    assert not in_scope(scope, "domain", "notexample.com") and not in_scope(scope, "domain", "example.com.evil.org")
    assert not in_scope(scope, "ip", "198.51.100.1") and in_scope("", "domain", "anything.org")


def test_triage_buckets_match_ramen_cve():
    b = triage.bucket
    assert b(True, None, None) == "kev_override"
    assert b(False, 7.0, 0.10) == "patch_now" and b(False, 9.8, 0.09) == "plan_and_patch"
    assert b(False, 6.9, 0.5) == "watch_closely" and b(False, 5.0, 0.01) == "deprioritize"
    assert b(False, None, 0.9) == "unknown" and b(False, 9.0, None) == "unknown"


def test_probabilities_never_look_certain():
    assert [triage.percent(p) for p in (0.99999, 0.0, 0.5)] == ["over 99.9%", "under 0.1%", "50.0%"]


def test_record_scores_keep_origins_apart():
    rec = {"containers": {"cna": {"metrics": [{"cvssV3_1": {"baseScore": 7.5}}, {"other": {"type": "x"}}]},
                          "adp": [{"title": "CISA ADP Vulnrichment", "metrics": [{"cvssV3_1": {"baseScore": 9.8}}]}]}}
    assert triage.record_scores(rec) == [("Vendor or CNA", "3", 7.5), ("CISA", "3", 9.8)]


def test_quake_matching():
    q = lambda lat, ts, mag=5.0: {"lat": lat, "lon": 10.0, "ts": ts, "mag": mag}  # noqa: E731
    got = feeds.merge_quakes([q(0, 1000), q(50, 1000)], [q(0.3, 1010, 5.2), q(0.1, 1500), q(50, 5000)])
    assert [g["status"] for g in got] == ["CORROBORATED", "LEAD", "LEAD", "LEAD"]
    # one report cannot confirm two different quakes
    assert sum(g["status"] == "CORROBORATED" for g in feeds.merge_quakes([q(0, 1000), q(0, 1005)], [q(0, 1001)])) == 1


def test_log_chain_detects_tampering(tmp_path):
    s = Store(tmp_path)
    for i in range(3):
        s.log("lookup", f"domain: {i}.example.com")
    assert s.verify_log() == {"ok": True, "entries": 3, "broken_at": None}
    s.run("UPDATE log SET detail='changed' WHERE id=2")
    assert s.verify_log()["broken_at"] == 2


def test_evidence_integrity_and_shared_files(tmp_path):
    s = Store(tmp_path)
    ids = [s.run("INSERT INTO cases(name,purpose,basis,scope,created_at) VALUES('n','p','b','','t')") for _ in range(2)]
    for c in ids:
        lk = s.run("INSERT INTO lookups(case_id,type,target,in_scope,started_at,state) VALUES(?,'ip','8.8.8.8',1,'t','done')", c)
        s.save_evidence(lk, "src", "https://x", 200, b"same list", "t")
    sha = s.one("SELECT sha256 FROM evidence")["sha256"]
    s.delete_case(ids[0])
    assert s.read_evidence(sha) == (b"same list", True)  # the other case still needs it
    (s.evidence_dir / sha).write_bytes(b"edited")
    assert s.read_evidence(sha)[1] is False
    s.delete_case(ids[1])
    assert not (s.evidence_dir / sha).exists()


@pytest.mark.parametrize("url", ["http://example.com/", "https://127.0.0.1/", "https://localhost/", "https://169.254.169.254/", "https://[::1]/"])
def test_network_guard(url):
    with pytest.raises(net.SourceError):
        asyncio.run(net._guard(httpx.Request("GET", url)))


def test_gateway_errors_get_one_retry(monkeypatch):
    monkeypatch.setattr(net, "RETRY_DELAY", 0)
    answers = [502, 200, 503, 503]

    async def run():
        async with net.make_client(httpx.MockTransport(lambda r: httpx.Response(answers.pop(0)))) as c:
            return [(await net.fetch(c, "GET", "https://x.example/"))[0] for _ in range(2)]
    assert asyncio.run(run()) == [200, 503] and not answers


def test_services_are_told_the_right_version():
    assert config.USER_AGENT == f"osint-workbench/{__version__}"


def test_env_file_works_without_docker(tmp_path, monkeypatch):
    for name in ("VT_API_KEY", "PORT", "GITHUB_TOKEN"):
        monkeypatch.setenv(name, "")  # so that everything is put back afterwards
        monkeypatch.delenv(name)
    monkeypatch.setenv("GITHUB_TOKEN", "from the shell")
    # Notepad can put a hidden mark (the "sig") in front of the first line, and Docker drops the quotes around a value.
    (tmp_path / ".env").write_text("PORT=9000\n# PORT=1\nVT_API_KEY = \"abc=1\" \n\nGITHUB_TOKEN=from the file\n", encoding="utf-8-sig")
    without_docker.load_env(tmp_path / ".env")
    without_docker.load_env(tmp_path / "missing")
    assert [config.key(n) for n in ("PORT", "VT_API_KEY", "GITHUB_TOKEN")] == ["9000", "abc=1", "from the shell"]


def test_report_escapes_outside_text():
    assert report.md("a|b\n# [x](http://evil) <img>") == r"a\|b \# \[x\](http://evil) \<img\>"


def test_paid_services_are_refused():
    for host in ("api.shodan.io", "haveibeenpwned.com", "www.dehashed.com"):
        async def go():
            async with net.make_client(httpx.MockTransport(lambda r: httpx.Response(200))) as c:
                await net.fetch(c, "GET", f"https://{host}/")  # noqa: B023
        with pytest.raises(net.SourceError, match="never uses paid"):
            asyncio.run(go())


def test_learning_content_matches_the_app():
    with open("app/static/learn.json", encoding="utf-8") as f:
        learn = json.load(f)
    assert set(guidance.BOUNDARIES) == set(TYPES)
    for p in learn["practice"]:
        target = normalise(p["type"], p["target"])
        assert in_scope(p["scope"], p["type"], target) and len(p["purpose"]) >= 10
    assert all(len(s) == 3 for p in learn["playbooks"] for s in p["steps"])


def test_guidance_suggests_pivots_without_repeats():
    claims = build_claims([ob("1.1.1.1", "dns", claim="Resolves to", pivot={"type": "ip", "value": "1.1.1.1"}),
                           ob("a.com", "x", claim="Official website", pivot={"type": "domain", "value": "A.com"}),
                           ob("1990", "a", claim="Founded", single=True), ob("1991", "b", claim="Founded", single=True)])
    got = guidance.suggest({"type": "domain", "target": "a.com", "claims": claims, "runs": [{"source": "crt.sh", "status": "failed"}]})
    assert [s["pivot"]["value"] for s in got["steps"] if s["kind"] == "pivot"] == ["1.1.1.1"]  # not the target itself
    titles = " ".join(s["title"] for s in got["steps"])
    assert "Founded" in titles and "crt.sh" in titles
