"""CVEs, file hashes and threat-intelligence mentions."""
import csv
import io
import json
from datetime import datetime, timezone

from .. import triage
from .base import expect, key, source


@source("NVD", "cve", "A")
async def nvd(ctx, cve):
    headers = {"apiKey": key("NVD_API_KEY")} if key("NVD_API_KEY") else {}
    d = expect(await ctx.get("https://services.nvd.nist.gov/rest/json/cves/2.0", params={"cveId": cve}, headers=headers), dict)
    link = f"https://nvd.nist.gov/vuln/detail/{cve}"
    for v in d.get("vulnerabilities") or []:
        ctx.add("Analysis status", v["cve"].get("vulnStatus"), "NVD analysts", single=True, authoritative=True, link=link)
        for version, score in triage.nvd_scores(v["cve"]):
            ctx.add(f"CVSS v{version} score", f"{score:.1f}", "NVD analysts", single=True, link=link)


@source("CVE.org", "cve", "A")
async def cveorg(ctx, cve):
    d = await ctx.get(f"https://cveawg.mitre.org/api/cve/{cve}")
    if d is None:
        return
    meta, cna = expect(d, dict)["cveMetadata"], d["containers"].get("cna") or {}
    program = dict(authoritative=True, link=f"https://www.cve.org/CVERecord?id={cve}")
    ctx.add("Record state", meta.get("state"), "CVE Program", single=True, **program)
    ctx.add("Published", (meta.get("datePublished") or "")[:10], "CVE Program", single=True, **program)
    ctx.add("Title", cna.get("title"), "CVE Program", **program)
    for desc in cna.get("descriptions") or []:
        if str(desc.get("lang", "")).startswith("en"):
            ctx.add("Description", desc.get("value"), "CVE Program", **program)
    for a in (cna.get("affected") or [])[:20]:
        if a.get("product"):
            ctx.add("Affected product", f"{a.get('vendor', '')} {a['product']}".strip(), "CVE Program", **program)
    for origin, version, score in triage.record_scores(d):
        ctx.add(f"CVSS v{version} score", f"{score:.1f}", origin, single=True, link=program["link"])
    for option in triage.ssvc_options(d):
        if option.get("Exploitation") == "active":
            ctx.add("Exploited in the wild", "yes", "CISA", link=program["link"], note="From CISA's assessment in the CVE record.")


@source("CISA KEV", "cve", "A", sends="nothing about the target (downloads a public list)")
async def kev(ctx, cve):
    for v in json.loads(await ctx.feed(triage.KEV))["vulnerabilities"]:
        if v["cveID"] == cve:
            opts = dict(authoritative=True, link=f"https://www.cisa.gov/known-exploited-vulnerabilities-catalog?field_cve={cve}")
            ctx.add("Exploited in the wild", "yes", "CISA", note=f"Added to the KEV catalog {v['dateAdded']}.", **opts)
            ctx.add("Required action", v.get("requiredAction"), "CISA", **opts)
            ctx.add("Used in ransomware", v.get("knownRansomwareCampaignUse"), "CISA", **opts)


@source("FIRST EPSS", "cve", "A")
async def epss(ctx, cve):
    d = expect(await ctx.get(triage.EPSS, params={"cve": cve}), dict)
    for r in d.get("data") or []:
        ctx.add("Exploitation probability (30 days)", triage.percent(float(r["epss"])), "FIRST EPSS model", single=True,
                authoritative=True, link="https://www.first.org/epss/",
                note=f"Model output dated {r['date']}; {triage.percent(float(r['percentile']))} of CVEs score the same or lower.")


@source("GitHub Advisories", "cve", "B")
async def ghsa(ctx, cve):
    headers = {"Authorization": f"Bearer {key('GITHUB_TOKEN')}"} if key("GITHUB_TOKEN") else {}
    for a in expect(await ctx.get("https://api.github.com/advisories", params={"cve_id": cve}, headers=headers), list):
        link = a.get("html_url")
        ctx.add("Advisory", a.get("ghsa_id"), "GitHub Advisory Database", link=link, authoritative=True)
        score = ((a.get("cvss_severities") or {}).get("cvss_v3") or {}).get("score")
        if score:
            ctx.add("CVSS v3 score", f"{score:.1f}", None, single=True, link=link,
                    note="GitHub may reuse NVD or vendor scores, so it does not count as independent.")
        for v in (a.get("vulnerabilities") or [])[:20]:
            pkg = v.get("package") or {}
            ctx.add("Affected package", f"{pkg.get('ecosystem')}: {pkg.get('name')} {v.get('vulnerable_version_range') or ''}",
                    "GitHub Advisory Database", link=link)


@source("EU Vulnerability Database", "cve", "A")
async def euvd(ctx, cve):
    d = expect(await ctx.get("https://euvdservices.enisa.europa.eu/api/search", params={"text": cve}), dict)
    for i in d.get("items") or []:
        if cve in (i.get("aliases") or "").split():
            link = f"https://euvd.enisa.europa.eu/vulnerability/{i['id']}"
            ctx.add("Advisory", i["id"], "ENISA", authoritative=True, link=link)
            if (i.get("baseScore") or 0) > 0:
                ctx.add(f"CVSS v{str(i.get('baseScoreVersion') or '3')[0]} score", f"{i['baseScore']:.1f}", None, single=True,
                        link=link, note="ENISA does not say who set this score, so it does not count as independent.")


@source("CIRCL hashlookup", "hash", "A")
async def hashlookup(ctx, value):
    algo = {32: "md5", 40: "sha1", 64: "sha256"}[len(value)]
    d = await ctx.get(f"https://hashlookup.circl.lu/lookup/{algo}/{value}")
    if d is None:
        return
    origin = str(expect(d, dict).get("source") or "CIRCL")
    ctx.add("Known file name", d.get("FileName"), origin)
    ctx.add("File size", d.get("FileSize"), origin, single=True)
    if isinstance(d.get("ProductCode"), dict):
        ctx.add("Ships with", d["ProductCode"].get("ProductName"), origin)
    ctx.add("Reported malicious by", d.get("KnownMalicious"), "CIRCL")
    ctx.add("In known-file database", d.get("db") or "yes", "CIRCL",
            note="Known means catalogued, not safe. These databases also contain hacking tools.")


@source("AlienVault OTX", "domain ip hash", "D")
async def otx(ctx, value):
    section = {"domain": "domain", "hash": "file", "ip": "IPv6" if ":" in value else "IPv4"}[ctx.kind]
    d = await ctx.get(f"https://otx.alienvault.com/api/v1/indicators/{section}/{value}/general", missing=(404, 400))
    if d is None:
        return
    link = f"https://otx.alienvault.com/indicator/{section.lower()}/{value}"
    for name in sorted({v.get("name") or v.get("message") or "" for v in expect(d, dict).get("validation") or []}):
        ctx.add("Allowlisted by OTX", name, "AlienVault OTX", link=link)
    pulses = (d.get("pulse_info") or {}).get("pulses") or []
    if pulses:
        count = f"{len(pulses)} or more" if len(pulses) >= 50 else str(len(pulses))
        ctx.add("Threat report mentions", f"{count} community reports", "OTX community", single=True, link=link,
                note="Anyone can publish a report, and popular legitimate sites are often swept in. A mention is not a verdict.")
        families = {str(f.get("display_name") if isinstance(f, dict) else f)
                    for p in pulses for f in p.get("malware_families") or []}
        for family in sorted(families)[:10]:
            ctx.add("Malware family mentioned", family, "OTX community", link=link)


@source("VirusTotal", "domain ip hash", "B", key="VT_API_KEY")
async def virustotal(ctx, value):
    section, page = {"domain": ("domains", "domain"), "ip": ("ip_addresses", "ip-address"), "hash": ("files", "file")}[ctx.kind]
    d = await ctx.get(f"https://www.virustotal.com/api/v3/{section}/{value}", headers={"x-apikey": key("VT_API_KEY")})
    if d is None:
        return
    a, link = expect(d, dict)["data"]["attributes"], f"https://www.virustotal.com/gui/{page}/{value}"
    s = a.get("last_analysis_stats") or {}
    ctx.add("Antivirus verdicts", f"{s.get('malicious', 0)} malicious, {s.get('suspicious', 0)} suspicious of {sum(s.values())}",
            "VirusTotal engines", single=True, link=link,
            note="Engines often share detections; one or two hits are often false positives.")
    ctx.add("Known file name", a.get("meaningful_name"), "VirusTotal submissions", link=link)
    if ctx.kind == "hash":
        ctx.add("File size", a.get("size"), "VirusTotal submissions", single=True, link=link)


@source("Red Hat", "cve", "A")
async def redhat(ctx, cve):
    d = await ctx.get(f"https://access.redhat.com/hydra/rest/securitydata/cve/{cve}.json")
    if d is None:
        return
    link = f"https://access.redhat.com/security/cve/{cve}"
    ctx.add("Red Hat severity", expect(d, dict).get("threat_severity"), "Red Hat analysts", single=True, authoritative=True, link=link,
            note="Rated for Red Hat's own products, so it can fairly differ from other scores.")
    ctx.add("Red Hat CVSS score", (d.get("cvss3") or {}).get("cvss3_base_score"), "Red Hat analysts", single=True,
            authoritative=True, link=link)


@source("OSV", "cve", "B")
async def osv(ctx, cve):
    d = await ctx.get(f"https://api.osv.dev/v1/vulns/{cve}")
    if d is None:
        return
    for alias in expect(d, dict).get("aliases") or []:
        ctx.add("Advisory", alias, None, link=f"https://osv.dev/vulnerability/{cve}", note="OSV republishes advisories from other databases.")


EXPLOIT = "Public code makes attacks easier, but some entries are broken, fake or malicious. Never run them outside a lab you own."


@source("Exploit-DB", "cve", "B", sends="nothing about the target (downloads a public list)")
async def exploit_db(ctx, cve):
    text = (await ctx.feed("https://gitlab.com/exploit-database/exploitdb/-/raw/main/files_exploits.csv", ttl=24 * 3600)).decode("utf-8", "replace")
    hits = [r for r in csv.DictReader(io.StringIO(text)) if cve in (r.get("codes") or "").split(";")]
    if hits:
        ctx.add("Public exploit code", "yes", "Exploit-DB", link=f"https://www.exploit-db.com/search?cve={cve[4:]}",
                note=f"{len(hits)} entries, {sum(r.get('verified') == '1' for r in hits)} verified. {EXPLOIT}")


@source("PoC-in-GitHub", "cve", "C")
async def poc_github(ctx, cve):
    d = await ctx.get(f"https://raw.githubusercontent.com/nomi-sec/PoC-in-GitHub/master/{cve.split('-')[1]}/{cve}.json")
    if d:
        ctx.add("Public exploit code", "yes", "GitHub repositories", note=f"{len(expect(d, list))} repositories mention it. {EXPLOIT}")


@source("Team Cymru malware hashes", "hash", "B")
async def malware_hash(ctx, value):
    d = expect(await ctx.get("https://dns.google/resolve", params={"name": f"{value}.hash.cymru.com", "type": "TXT"}), dict)
    for a in d.get("Answer") or []:
        seen, rate = a["data"].strip('"').split()[:2]
        ctx.add("Known malware", "yes", "Team Cymru", link="https://hash.cymru.com/",
                note=f"{rate}% of antivirus engines detected it on {datetime.fromtimestamp(int(seen), timezone.utc).date()}.")
