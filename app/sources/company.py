"""Companies. Facts come only from records whose name matches exactly; everything else is listed as a candidate."""
import csv
import io
import json
import re
from xml.etree import ElementTree

from .base import SourceError, expect, key, source

CANDIDATE = "Matched on name only. Confirm it is the right entity before using it."
SHORT = {"incorporated": "inc", "corporation": "corp", "company": "co", "limited": "ltd"}


def canon(name: str) -> str:
    words = re.sub(r"[^\w\s&]", "", (name or "").casefold()).split()
    return " ".join(SHORT.get(w, w) for w in words)


@source("GLEIF", "company", "A")
async def gleif(ctx, name):
    d = expect(await ctx.get("https://api.gleif.org/api/v1/lei-records",
                             params={"filter[entity.legalName]": name, "page[size]": 10}), dict)
    rows = [r["attributes"] for r in d.get("data") or []]
    exact = [a for a in rows if canon(a["entity"]["legalName"]["name"]) == canon(name)]
    if len(exact) == 1:
        a, e = exact[0], exact[0]["entity"]
        hq = e.get("headquartersAddress") or {}
        opts = dict(single=True, link=f"https://search.gleif.org/#/record/{a['lei']}")
        ctx.add("Legal name", e["legalName"]["name"], "GLEIF register", authoritative=True, **opts)
        ctx.add("LEI", a["lei"], "GLEIF register", authoritative=True, **opts)
        ctx.add("Country", hq.get("country"), "GLEIF register", **opts)
        ctx.add("Headquarters city", hq.get("city"), "GLEIF register", **opts)
        ctx.add("Jurisdiction", e.get("jurisdiction"), "GLEIF register", **opts)
        ctx.add("Founded (year)", (e.get("creationDate") or "")[:4], "GLEIF register", **opts)
        ctx.add("Entity status", e.get("status"), "GLEIF register", **opts)
        for other in e.get("otherNames") or []:
            ctx.add("Other name", other.get("name"), "GLEIF register", link=opts["link"],
                    note=str(other.get("type") or "").replace("_", " ").capitalize())
    elif exact:
        ctx.message = f"{len(exact)} entities share this exact name, so no facts were assumed"
    for a in rows:
        if len(exact) != 1 or a is not exact[0]:
            legal = a["entity"]["legalName"]["name"]
            ctx.add("Candidate entity", f"{legal} ({a['entity'].get('jurisdiction')}, LEI {a['lei']})", "GLEIF register",
                    note=CANDIDATE, link=f"https://search.gleif.org/#/record/{a['lei']}",
                    pivot={"type": "company", "value": legal})


@source("Wikidata", "company", "C")
async def wikidata(ctx, name):
    api = "https://www.wikidata.org/w/api.php"
    d = expect(await ctx.get(api, params={"action": "wbsearchentities", "search": name, "language": "en",
                                          "format": "json", "limit": 5}), dict)
    hits = d.get("search") or []
    exact = next((h for h in hits if canon(h.get("label")) == canon(name)), None)
    for h in hits:
        if h is not exact:
            ctx.add("Candidate entity", f"{h.get('label')}: {h.get('description', 'no description')}", "Wikidata",
                    note=CANDIDATE, link=f"https://www.wikidata.org/wiki/{h['id']}")
    if not exact:
        return
    qid = exact["id"]
    link = f"https://www.wikidata.org/wiki/{qid}"
    entity = expect(await ctx.get(api, params={"action": "wbgetentities", "ids": qid, "props": "claims",
                                               "format": "json"}), dict)["entities"][qid]
    evidence = ctx.last_evidence

    def values(prop):
        rows = [c for c in (entity.get("claims") or {}).get(prop) or [] if c.get("rank") != "deprecated"]
        rows = [c for c in rows if c.get("rank") == "preferred"] or rows
        return [c["mainsnak"]["datavalue"]["value"] for c in rows if "datavalue" in c["mainsnak"]]

    country, city = ([v["id"] for v in values(p)[:1]] for p in ("P17", "P159"))
    refs = {}
    if country + city:
        refs = expect(await ctx.get(api, params={"action": "wbgetentities", "ids": "|".join(country + city),
                                                 "props": "labels|claims", "languages": "en", "format": "json"}), dict)["entities"]
    ctx.last_evidence = evidence
    opts = dict(single=True, link=link, note="Community-edited. Check the citation on the Wikidata page.")
    for i in country:
        iso = (refs[i].get("claims") or {}).get("P297")
        ctx.add("Country", iso[0]["mainsnak"]["datavalue"]["value"] if iso else None, "Wikidata", **opts)
    for i in city:
        ctx.add("Headquarters city", ((refs[i].get("labels") or {}).get("en") or {}).get("value"), "Wikidata", **opts)
    for v in values("P571")[:1]:
        ctx.add("Founded (year)", v["time"][1:5], "Wikidata", **opts)
    for v in values("P1278")[:1]:
        ctx.add("LEI", v, None, single=True, link=link, note="LEIs are issued through GLEIF, so this does not count twice.")
    for v in values("P856")[:3]:
        host = re.sub(r"^https?://(www\.)?", "", v).split("/")[0]
        ctx.add("Official website", host, "Wikidata", link=link, note=opts["note"], pivot={"type": "domain", "value": host})


@source("SEC EDGAR", "company", "A", key="SEC_USER_AGENT",
        sends="your SEC_USER_AGENT contact text; a public list is searched locally, then the match's SEC number is sent")
async def sec(ctx, name):
    headers = {"User-Agent": key("SEC_USER_AGENT")}
    rows = expect(await ctx.get("https://www.sec.gov/files/company_tickers.json", headers=headers), dict).values()
    hits = {r["cik_str"] for r in rows if canon(r["title"]) == canon(name)}
    if len(hits) != 1:
        ctx.message = "covers listed companies only, and needs one exact name match"
        return
    cik = f"{hits.pop():010d}"
    d = expect(await ctx.get(f"https://data.sec.gov/submissions/CIK{cik}.json", headers=headers), dict)
    opts = dict(single=True, link=f"https://www.sec.gov/edgar/browse/?CIK={cik}")
    ctx.add("SEC number (CIK)", cik, "SEC filings", authoritative=True, **opts)
    ctx.add("Headquarters city", ((d.get("addresses") or {}).get("business") or {}).get("city"), "SEC filings", **opts)
    ctx.add("LEI", d.get("lei"), "SEC filings", **opts)
    ctx.add("Industry", d.get("sicDescription"), "SEC filings", **opts)


@source("ProPublica Nonprofits", "company", "B")
async def propublica(ctx, name):
    d = await ctx.get("https://projects.propublica.org/nonprofits/api/v2/search.json", params={"q": name})
    if d is None:
        return
    for o in expect(d, dict).get("organizations") or []:
        if canon(o["name"]) == canon(name):
            ctx.add("US nonprofit with this name", f"{o['name']} ({o.get('city')}, {o.get('state')}, EIN {o.get('strein')})",
                    "IRS filings", link=f"https://projects.propublica.org/nonprofits/organizations/{o['ein']}", note=CANDIDATE)


@source("OFAC sanctions list", "company crypto", "A", sends="nothing about the target (downloads a public list)")
async def ofac(ctx, target):
    text = (await ctx.feed("https://www.treasury.gov/ofac/downloads/sdn.csv", ttl=24 * 3600)).decode("latin-1")
    rows = [r for r in csv.reader(io.StringIO(text)) if len(r) >= 12]
    if len(rows) < 1000:
        raise SourceError("the downloaded list looks incomplete")
    ofac_name = "US Treasury (OFAC)"
    wanted = re.compile(rf"Digital Currency Address - \w+ {re.escape(target)}(?!\w)", re.I)
    for r in rows:
        link = f"https://sanctionssearch.ofac.treas.gov/Details.aspx?id={r[0].strip()}"
        if ctx.kind == "crypto":
            if wanted.search(r[11]):
                ctx.add("On sanctions list", f"OFAC SDN: {r[1]}", ofac_name, authoritative=True, link=link)
        elif canon(r[1]) == canon(target):
            ctx.add("Name on sanctions list", f"OFAC SDN: {r[1]} ({r[3]})", ofac_name, link=link,
                    note="A name match is not an identity match. Compare addresses and identifiers.")
    if ctx.kind == "company":
        ctx.message = "checked primary names for an exact match; aliases and near-matches were not checked"


@source("CourtListener", "company", "A", key="COURTLISTENER_TOKEN")
async def courtlistener(ctx, name):
    phrase = name.replace('"', "")
    d = expect(await ctx.get("https://www.courtlistener.com/api/rest/v4/search/",
                             params={"q": f'caseName:"{phrase}"', "type": "r"},
                             headers={"Authorization": f"Token {key('COURTLISTENER_TOKEN')}"}), dict)
    ctx.message = f"{d.get('count', 0)} matching dockets, first 20 kept; PACER may hold more"
    for r in (d.get("results") or [])[:20]:
        ctx.add("Federal docket", f"{r.get('caseName')} ({r.get('docketNumber')}, filed {r.get('dateFiled')})",
                "Federal courts (RECAP)", note=CANDIDATE,
                link="https://www.courtlistener.com" + (r.get("docket_absolute_url") or ""))


@source("UN sanctions list", "company", "A", sends="nothing about the target (downloads a public list)")
async def un_sanctions(ctx, name):
    root = ElementTree.fromstring(await ctx.feed("https://scsanctions.un.org/resources/xml/en/consolidated.xml", ttl=24 * 3600))
    entities = root.findall(".//ENTITY")
    if len(entities) < 50:
        raise SourceError("the downloaded list looks incomplete")
    for e in entities:
        names = [e.findtext("FIRST_NAME") or "", *(a.findtext("ALIAS_NAME") or "" for a in e.findall("ENTITY_ALIAS"))]
        if canon(name) in {canon(n) for n in names if n}:
            ctx.add("Name on sanctions list", f"UN Security Council: {names[0].strip()} ({e.findtext('REFERENCE_NUMBER')})",
                    "UN Security Council", link="https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list",
                    note="A name match is not an identity match. Compare addresses and identifiers.")
    ctx.message = "checked names and aliases of organizations for an exact match"


@source("ICIJ Offshore Leaks", "company", "B")
async def icij(ctx, name):
    d = expect(await ctx.get("https://offshoreleaks.icij.org/api/v1/reconcile",
                             params={"queries": json.dumps({"q0": {"query": name, "limit": 10}})}), dict)
    for r in ((d.get("q0") or {}).get("result") or []):
        if canon(r.get("name")) == canon(name):
            ctx.add("Offshore Leaks entry", f"{r['name']} ({r.get('description') or r.get('id')})", "ICIJ leaked records",
                    link=str(r.get("id")) if str(r.get("id")).startswith("http") else f"https://offshoreleaks.icij.org/nodes/{r.get('id')}",
                    note="Offshore companies have lawful uses, and being listed is not evidence of wrongdoing.")


@source("USAspending", "company", "A")
async def usaspending(ctx, name):
    d = expect(await ctx.get("https://api.usaspending.gov/api/v2/search/spending_by_award/", method="POST", json={
        "filters": {"recipient_search_text": [name], "award_type_codes": ["A", "B", "C", "D"]}, "limit": 25, "page": 1,
        "fields": ["Award ID", "Recipient Name", "Award Amount", "Awarding Agency"]}), dict)
    for r in d.get("results") or []:
        if canon(r.get("Recipient Name")) == canon(name):
            ctx.add("US government contract", f"{r.get('Awarding Agency')}: ${r.get('Award Amount') or 0:,.0f} ({r.get('Award ID')})",
                    "US Treasury (USAspending)", authoritative=True, note=CANDIDATE,
                    link=f"https://www.usaspending.gov/award/{r.get('generated_internal_id')}")


@source("FDIC BankFind", "company", "A")
async def fdic(ctx, name):
    phrase = re.sub(r'["\\]', "", name)
    d = expect(await ctx.get("https://api.fdic.gov/banks/institutions", params={
        "search": f'NAME:"{phrase}"', "limit": 10, "format": "json", "fields": "NAME,CITY,STALP,ACTIVE,CERT,ESTYMD"}), dict)
    for r in d.get("data") or []:
        b = r["data"]
        if canon(b.get("NAME")) == canon(name):
            ctx.add("US insured bank", f"{b['NAME']} ({b.get('CITY')}, {b.get('STALP')}, {'active' if b.get('ACTIVE') else 'closed'})",
                    "FDIC", authoritative=True, link=f"https://banks.data.fdic.gov/bankfind-suite/bankfind/details/{b.get('CERT')}", note=CANDIDATE)


@source("Research Organization Registry", "company", "B")
async def ror(ctx, name):
    d = expect(await ctx.get("https://api.ror.org/v2/organizations", params={"query": f'"{name}"'}), dict)
    for o in d.get("items") or []:
        names = [n["value"] for n in o.get("names") or [] if "acronym" not in n.get("types", [])]
        if canon(name) not in {canon(n) for n in names}:
            continue
        place = ((o.get("locations") or [{}])[0]).get("geonames_details") or {}
        opts = dict(single=True, link=o["id"], note="Covers universities, labs and other research bodies.")
        ctx.add("Country", place.get("country_code"), "ROR", **opts)
        ctx.add("Headquarters city", place.get("name"), "ROR", **opts)
        ctx.add("Founded (year)", o.get("established"), "ROR", **opts)
        return


@source("Federal Register", "company", "A")
async def federal_register(ctx, name):
    phrase = name.replace('"', "")
    d = expect(await ctx.get("https://www.federalregister.gov/api/v1/documents.json",
                             params={"conditions[term]": f'"{phrase}"', "per_page": 5, "fields[]": ["title", "html_url", "publication_date"]}), dict)
    for r in d.get("results") or []:
        ctx.add("US Federal Register notice", f"{r['title']} ({r['publication_date']})", "Federal Register", link=r["html_url"], note=CANDIDATE)
    ctx.message = f"{d.get('count', 0)} documents mention this phrase; first 5 kept"
