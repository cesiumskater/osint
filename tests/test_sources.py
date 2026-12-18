"""Newer sources against answers captured from the real services (tests/data/answers.json). No network."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest

from app import engine, net
from app.db import Store
from app.targets import normalise

ANSWERS = json.loads((Path(__file__).parent / "data" / "answers.json").read_text(encoding="utf-8"))
TEXT = {"lists.blocklist.de": "198.51.100.1\n8.8.4.4\n", "cinsscore.com": "8.8.4.4\n",
        "standards-oui.ieee.org": "Registry,Assignment,Organization Name,Organization Address\nMA-L,FCFBFB,\"Cisco Systems, Inc\",x\n",
        "gitlab.com": "id,codes,verified\n1,CVE-2021-44228;X,1\n"}


def answer(request):
    host, q = request.url.host, str(request.url)
    if "hash.cymru.com" in q:
        return httpx.Response(200, json=ANSWERS["hash.cymru.com"])
    if host in TEXT:
        return httpx.Response(200, text=TEXT[host])
    return httpx.Response(200, json=ANSWERS[host]) if host in ANSWERS else httpx.Response(404)


def look(tmp_path, monkeypatch, kind, target):
    monkeypatch.setattr(net, "feeds", net.FeedCache())
    store = Store(tmp_path)
    case = store.run("INSERT INTO cases(name,purpose,basis,scope,created_at) VALUES('n','p','b','','t')")

    async def go():
        async with net.make_client(httpx.MockTransport(answer)) as client:
            lookup = engine.start(client, store, case, kind, normalise(kind, target), True, "")
            await asyncio.gather(*engine._tasks)
            return engine.result(store, lookup)
    res = asyncio.run(go())
    broken = [r for r in res["runs"] if "could not read" in (r["message"] or "")]
    return {(c["claim"], c["value"]): c["status"] for c in res["claims"]}, broken


@pytest.mark.parametrize("kind,target,expected", [
    ("ip", "8.8.4.4", {("Reported attacking others", "yes"): "CORROBORATED"}),
    ("domain", "malware.testcategory.com", {("Flagged as dangerous", "yes"): "LEAD", ("Popularity rank", "695 worldwide on 2026-12-17"): "LEAD"}),
    ("asn", "AS15169", {("Registered to", "Google LLC"): "LEAD", ("Kind of network", "Content"): "LEAD"}),
    ("email", "a@mailinator.com", {("Throwaway address", "yes"): "LEAD"}),
    ("phone", "+44 20 7946 0018", {("Country", "GB"): "LEAD", ("Numbering area", "London"): "LEAD"}),
    ("vin", "1HGCM82633A004352", {("Check digit", "valid"): "AUTHORITATIVE", ("Model", "Accord"): "AUTHORITATIVE"}),
    ("mac", "fc:fb:fb:01:fa:21", {("Network chip maker", "Cisco Systems, Inc"): "AUTHORITATIVE"}),
    ("mac", "da:a1:19:00:00:01", {("Randomized address", "yes"): "AUTHORITATIVE"}),
    ("place", "48.8584, 2.2945", {("In country", "FR"): "LEAD", ("Landmark nearby", "Eiffel Tower (20 m)"): "LEAD", ("Elevation", "36 m"): "LEAD"}),
    ("cve", "CVE-2021-44228", {("Red Hat severity", "Critical"): "AUTHORITATIVE", ("Public exploit code", "yes"): "LEAD"}),
    ("hash", "44d88612fea8a8f36de82e1278abb02f", {("Known malware", "yes"): "LEAD"}),
    ("crypto", "17TMc2UkVRSga2yYvuxSD9Q1XyB2EPRjTF", {("Reported ransomware payments", "Netwalker (Mailto)"): "LEAD"}),
    ("company", "Example Corp", {("US government contract", "Department of Defense: $421,016 (W91WAW11F0017)"): "AUTHORITATIVE"}),
    ("company", "JPMorgan Chase Bank, National Association", {("US insured bank", "JPMorgan Chase Bank, National Association (Columbus, OH, active)"): "AUTHORITATIVE"}),
])
def test_source_answers(tmp_path, monkeypatch, kind, target, expected):
    claims, broken = look(tmp_path, monkeypatch, kind, target)
    assert expected.items() <= claims.items()
    assert not broken, broken
