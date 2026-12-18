"""CVE triage.

The five-bucket decision table and its default thresholds come from ramen-cve
(https://github.com/cesiumskater/CTI-CTH-Ramen-Budget, MIT, Copyright (c) 2026 Danny Page).
"""
import asyncio
import json
import re

from . import net
from .net import SourceError

KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS = "https://api.first.org/data/v1/epss"
CVSS_THRESHOLD, EPSS_THRESHOLD = 7.0, 0.10
MAX_CVES = 50
CVE_RE = re.compile(r"CVE-\d{4}-\d{4,19}", re.I)

BUCKETS = {
    "kev_override": ("Known exploited", "Patch first. CISA confirms this is being exploited."),
    "patch_now": ("Patch now", "Severe, and likely to be exploited soon."),
    "plan_and_patch": ("Plan and patch", "Severe, but exploitation is unlikely so far. Use the normal patch cycle."),
    "watch_closely": ("Watch closely", "Less severe, but likely to be exploited. Watch it, or patch early if exposed."),
    "deprioritize": ("Low priority", "Less severe and unlikely to be exploited. Use routine maintenance."),
    "unknown": ("Not enough data", "A score is missing, so check this one by hand."),
}


def bucket(kev: bool, cvss: float | None, epss: float | None) -> str:
    if kev:
        return "kev_override"
    if cvss is None or epss is None:
        return "unknown"
    if cvss >= CVSS_THRESHOLD:
        return "patch_now" if epss >= EPSS_THRESHOLD else "plan_and_patch"
    return "watch_closely" if epss >= EPSS_THRESHOLD else "deprioritize"


def percent(p: float) -> str:
    """Never round a probability to a flat 0% or 100%."""
    return "over 99.9%" if p >= 0.999 else "under 0.1%" if p < 0.001 else f"{p:.1%}"


def extract(text: str) -> list[str]:
    return list(dict.fromkeys(m.upper() for m in CVE_RE.findall(text)))


def _metrics(container, origin):
    for m in container.get("metrics") or []:
        for name, data in m.items():
            if name.startswith("cvssV") and name[5] in "34" and isinstance(data, dict) and data.get("baseScore") is not None:
                yield origin, name[5], float(data["baseScore"])


def record_scores(record) -> list[tuple]:
    """(origin, CVSS major version, score) from a CVE.org record, keeping the vendor and CISA apart."""
    containers = record.get("containers") or {}
    found = list(_metrics(containers.get("cna") or {}, "Vendor or CNA"))
    for adp in containers.get("adp") or []:
        if "CISA" in (adp.get("title") or ""):
            found += _metrics(adp, "CISA")
    return found


def nvd_scores(cve) -> list[tuple]:
    """(CVSS major version, score) set by NVD's own analysts. NVD also republishes vendor and CISA scores; skip those."""
    return [(m["cvssData"]["version"][0], float(m["cvssData"]["baseScore"]))
            for name in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30")
            for m in (cve.get("metrics") or {}).get(name) or [] if m.get("source") == "nvd@nist.gov"]


def ssvc_options(record) -> list[dict]:
    return [o for adp in (record.get("containers") or {}).get("adp") or [] for m in adp.get("metrics") or []
            if (m.get("other") or {}).get("type") == "ssvc" for o in m["other"]["content"].get("options") or []]


async def _record(client, cve, limit):
    async with limit:
        status, body, _ = await net.fetch(client, "GET", f"https://cveawg.mitre.org/api/cve/{cve}")
    if status == 404:
        return None
    if status != 200:
        raise SourceError(f"CVE.org returned HTTP {status}")
    return json.loads(body)


async def run(client, cves: list[str]) -> dict:
    async def probabilities():
        status, body, _ = await net.fetch(client, "GET", EPSS, params={"cve": ",".join(cves), "limit": 100})
        if status != 200:
            raise SourceError(f"EPSS returned HTTP {status}")
        return {r["cve"]: float(r["epss"]) for r in json.loads(body)["data"]}

    limit = asyncio.Semaphore(6)
    kev, epss, *records = await asyncio.gather(
        net.feeds.get(client, KEV), probabilities(), *(_record(client, c, limit) for c in cves), return_exceptions=True)
    if isinstance(kev, Exception):
        # Without KEV the most important bucket would silently be empty, so refuse rather than mislead.
        raise SourceError("CISA's exploited list is unavailable, so triage would be misleading. Try again shortly.")
    warnings = [f"EPSS is unavailable: {epss}"] if isinstance(epss, Exception) else []
    epss = {} if isinstance(epss, Exception) else epss
    known = {v["cveID"]: v for v in json.loads(kev[0])["vulnerabilities"]}

    rows = []
    for cve, rec in zip(cves, records):
        if isinstance(rec, Exception):
            warnings.append(f"{cve}: no CVE.org record was retrieved ({rec})")
        ok = isinstance(rec, dict)
        scores = record_scores(rec) if ok else []
        # Use the highest published score, so a disagreement never hides a severe rating.
        cvss = max((s for _, _, s in scores), default=None)
        chance = epss.get(cve)
        b = bucket(cve in known, cvss, chance)
        cna = (rec["containers"].get("cna") or {}) if ok else {}
        text = cna.get("title") or next((d["value"] for d in cna.get("descriptions") or []), "")
        rows.append({
            "cve": cve, "bucket": b, "label": BUCKETS[b][0], "action": BUCKETS[b][1], "cvss": cvss, "epss": chance,
            "scores": [{"origin": o, "version": v, "score": s} for o, v, s in scores],
            "disagree": any(len({s for _, v2, s in scores if v2 == v}) > 1 for v in "34"),
            "kev_due": known.get(cve, {}).get("dueDate"), "kev_added": known.get(cve, {}).get("dateAdded"),
            "ransomware": known.get(cve, {}).get("knownRansomwareCampaignUse") == "Known",
            "title": (text[:197] + "..." if len(text) > 200 else text) or ("No CVE.org record" if rec is None else "")})
    order = list(BUCKETS)
    rows.sort(key=lambda r: (order.index(r["bucket"]), -(r["epss"] or 0), -(r["cvss"] or 0)))
    return {"rows": rows, "warnings": warnings, "kev_fetched": kev[1]}
