"""Domains and IP addresses."""
import ipaddress
import json

from .base import NotApplicable, SourceError, expect, key, source

CT = "Certificate Transparency logs"
ZONE = "Domain's own DNS zone"
MAX_NAMES = 300


def _vcard(entity, name):
    for item in (entity.get("vcardArray") or [None, []])[1]:
        if item[0] == name and isinstance(item[3], str):
            return item[3]
    return None


def _names(ctx, domain, names, origin, link, note=""):
    clean = sorted({n.lower().rstrip(".") for n in names if n and "*" not in n and " " not in n and "@" not in n})
    subs = [n for n in clean if n.endswith("." + domain)]
    for n in subs[:MAX_NAMES]:
        ctx.add("Subdomain", n, origin, link=link, pivot={"type": "domain", "value": n},
                note=note or "Seen at some point; it may no longer be live.")
    if len(subs) > MAX_NAMES:
        ctx.message = f"kept {MAX_NAMES} of {len(subs)} subdomains; the rest are in the raw evidence"


@source("RDAP (domain registry)", "domain", "A")
async def rdap_domain(ctx, domain):
    parts, d, name = domain.split("."), None, domain
    # Registries only know registrable names, so walk up from www.example.co.uk.
    for i in range(len(parts) - 1):
        name = ".".join(parts[i:])
        d = await ctx.get(f"https://rdap.org/domain/{name}", missing=(404, 400))
        if d is not None:
            break
    if d is None:
        ctx.message = "not registered, or this registry does not offer RDAP"
        return
    expect(d, dict)
    origin, link = "Domain registry", f"https://rdap.org/domain/{name}"
    opts = dict(single=True, authoritative=True, link=link)
    if name != domain:
        ctx.add("Registered domain", name, origin, pivot={"type": "domain", "value": name}, **opts)
    for e in d.get("entities") or []:
        roles = e.get("roles") or []
        if "registrar" in roles:
            ctx.add("Registrar", _vcard(e, "fn"), origin, **opts)
        if "registrant" in roles:
            ctx.add("Registrant", _vcard(e, "org") or _vcard(e, "fn"), origin, link=link,
                    note="Supplied by the registrant and not verified by the registry.")
    events = {"registration": "Registered on", "expiration": "Registration expires", "last changed": "Registration changed"}
    for ev in d.get("events") or []:
        if ev.get("eventAction") in events:
            ctx.add(events[ev["eventAction"]], (ev.get("eventDate") or "")[:10], origin, **opts)
    if name == domain:
        for ns in d.get("nameservers") or []:
            ctx.add("Name server", (ns.get("ldhName") or "").lower().rstrip("."), origin, link=link)


CODES = {"A": 1, "AAAA": 28, "MX": 15, "NS": 2, "TXT": 16, "CNAME": 5}
DNS_CLAIMS = {"A": "Resolves to", "AAAA": "Resolves to", "MX": "Mail server", "NS": "Name server",
              "TXT": "TXT record", "CNAME": "Alias of"}


async def _dns(ctx, domain, url, headers=None):
    async def ask(name, rtype):
        d = expect(await ctx.get(url, params={"name": name, "type": rtype}, headers=headers), dict)
        if d.get("Status") not in (0, 3):  # 3 = the name does not exist, which is an answer
            raise SourceError(f"DNS error code {d.get('Status')}")
        return [a["data"] for a in d.get("Answer") or [] if a.get("type") == CODES[rtype]]

    # One at a time, so each record stays tied to its own stored response.
    for rtype, claim in DNS_CLAIMS.items():
        for answer in await ask(domain, rtype):
            pivot = None
            if rtype == "TXT":
                value = answer.replace('" "', "").strip('"')
            elif rtype == "MX":
                value = answer.split()[-1].rstrip(".").lower() or "none (domain refuses mail)"
            else:
                value = answer.rstrip(".").lower()
            if rtype in ("A", "AAAA"):
                pivot = {"type": "ip", "value": value}
            ctx.add(claim, value, ZONE, authoritative=True, pivot=pivot)
    for answer in await ask(f"_dmarc.{domain}", "TXT"):
        if "v=dmarc1" in answer.lower():
            ctx.add("DMARC policy", answer.replace('" "', "").strip('"'), ZONE, authoritative=True)


@source("Google Public DNS", "domain", "A")
async def dns_google(ctx, domain):
    await _dns(ctx, domain, "https://dns.google/resolve")


@source("Cloudflare DNS", "domain", "A")
async def dns_cloudflare(ctx, domain):
    await _dns(ctx, domain, "https://cloudflare-dns.com/dns-query", {"accept": "application/dns-json"})


@source("crt.sh", "domain", "A")
async def crtsh(ctx, domain):
    rows = expect(await ctx.get("https://crt.sh/", params={"q": f"%.{domain}", "output": "json"}, timeout=45), list)
    link = f"https://crt.sh/?q=%25.{domain}"
    if rows:
        ctx.add("Earliest certificate", min(r.get("not_before") or "9" for r in rows)[:10], CT, link=link)
    _names(ctx, domain, {n for r in rows for n in (r.get("name_value") or "").split("\n")}, CT, link)


@source("Cert Spotter", "domain", "A")
async def certspotter(ctx, domain):
    rows = expect(await ctx.get("https://api.certspotter.com/v1/issuances", params={
        "domain": domain, "include_subdomains": "true", "expand": ["dns_names", "issuer"]}), list)
    for issuer in sorted({(r.get("issuer") or {}).get("friendly_name") or "" for r in rows}):
        ctx.add("Certificate issuer", issuer, CT)
    _names(ctx, domain, {n for r in rows for n in r.get("dns_names") or []}, CT, "https://sslmate.com/certspotter/")


@source("HackerTarget", "domain", "C")
async def hackertarget(ctx, domain):
    text = str(await ctx.get("https://api.hackertarget.com/hostsearch/", params={"q": domain}) or "")
    if "API count exceeded" in text:
        raise SourceError("free daily quota used up")
    if text.startswith("error") or "No DNS A records" in text:
        return
    _names(ctx, domain, {line.split(",")[0] for line in text.splitlines()}, None,
           "https://hackertarget.com/find-dns-host-records/",
           "HackerTarget combines several public data sets, so it does not count as independent.")


@source("urlscan.io", "domain", "B")
async def urlscan(ctx, domain):
    d = expect(await ctx.get("https://urlscan.io/api/v1/search/", params={"q": f"page.domain:{domain}", "size": 100}), dict)
    rows, crawls = d.get("results") or [], "urlscan.io crawls"
    _names(ctx, domain, {(r.get("page") or {}).get("domain") for r in rows}, crawls,
           f"https://urlscan.io/search/#page.domain:{domain}")
    own = [r for r in rows if (r.get("page") or {}).get("domain") == domain]
    if own:
        p, link = own[0]["page"], f"https://urlscan.io/result/{own[0].get('_id')}/"
        seen = f"As of {own[0]['task']['time'][:10]}, from someone else's earlier public scan."
        ctx.add("Page title", p.get("title"), crawls, link=link, note=seen)
        ctx.add("Web server", p.get("server"), crawls, link=link, note=seen)
        ctx.add("Hosting network", p.get("asnname"), crawls, link=link, note=seen)


@source("Wayback Machine", "domain", "A")
async def wayback(ctx, domain):
    rows = await ctx.get("https://web.archive.org/cdx/search/cdx", timeout=40, params={
        "url": domain, "output": "json", "limit": 1, "fl": "timestamp,original"})
    if not rows:
        return
    if len(expect(rows, list)) > 1:
        ts = rows[1][0]
        ctx.add("First archived", f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}", "Internet Archive", single=True, authoritative=True,
                link=f"https://web.archive.org/web/{ts}/{domain}",
                note="A previous owner may have held the domain then.")


# --- IP addresses -----------------------------------------------------------
GEO_NOTE = "Geolocation estimates where a network is, not where a device or person is."
REGISTRY = "Regional internet registry"


@source("RDAP (IP registry)", "ip", "A")
async def rdap_ip(ctx, ip):
    d = await ctx.get(f"https://rdap.org/ip/{ip}")
    if d is None:
        return
    expect(d, dict)
    link = f"https://rdap.org/ip/{ip}"
    ctx.add("Network name", d.get("name"), REGISTRY, single=True, authoritative=True, link=link)
    ctx.add("Registered range", f"{d.get('startAddress')} - {d.get('endAddress')}", REGISTRY,
            single=True, authoritative=True, link=link)
    for e in d.get("entities") or []:
        if "registrant" in (e.get("roles") or []):
            ctx.add("Range registered to", _vcard(e, "fn"), REGISTRY, authoritative=True, link=link)
        for sub in [e, *(e.get("entities") or [])]:
            if "abuse" in (sub.get("roles") or []):
                ctx.add("Abuse contact", _vcard(sub, "email"), REGISTRY, authoritative=True, link=link)


@source("RIPEstat", "ip", "A")
async def ripestat(ctx, ip):
    base, link = "https://stat.ripe.net/data", f"https://stat.ripe.net/{ip}"
    d = expect(await ctx.get(f"{base}/network-info/data.json", params={"resource": ip}), dict)["data"]
    asns = sorted(f"AS{a}" for a in d.get("asns") or [])
    ctx.add("Announced by AS", ", ".join(asns), "RIPE route collectors", single=True, link=link,
            pivot={"type": "asn", "value": asns[0]} if len(asns) == 1 else None)
    ctx.add("Announced prefix", d.get("prefix"), "RIPE route collectors", single=True, link=link)
    geo = expect(await ctx.get(f"{base}/maxmind-geo-lite/data.json", params={"resource": ip}), dict)["data"]
    for res in geo.get("located_resources") or []:
        for loc in (res.get("locations") or [])[:1]:
            ctx.add("Located in country", loc.get("country"), "MaxMind", single=True, note=GEO_NOTE, link=link,
                    lat=loc.get("latitude"), lon=loc.get("longitude"))
            ctx.add("Located in city", loc.get("city"), "MaxMind", single=True, note=GEO_NOTE, link=link)


@source("Team Cymru", "ip", "A")
async def cymru(ctx, ip):
    addr = ipaddress.ip_address(ip)
    reversed_ip = addr.reverse_pointer.removesuffix(".in-addr.arpa").removesuffix(".ip6.arpa")
    zone = "origin" if addr.version == 4 else "origin6"
    d = expect(await ctx.get("https://dns.google/resolve",
                             params={"name": f"{reversed_ip}.{zone}.asn.cymru.com", "type": "TXT"}), dict)
    rows = [a["data"].strip('"').split("|") for a in d.get("Answer") or []]
    if rows:
        # Several prefixes can come back; the most specific one is the route in use.
        best = max(rows, key=lambda r: int(r[1].strip().split("/")[1]))
        ctx.add("Announced by AS", ", ".join(sorted(f"AS{a}" for a in best[0].split())), "Team Cymru route feeds", single=True)
        ctx.add("Announced prefix", best[1].strip(), "Team Cymru route feeds", single=True)


@source("Reverse DNS", "ip", "A")
async def ptr(ctx, ip):
    name = ipaddress.ip_address(ip).reverse_pointer
    d = expect(await ctx.get("https://dns.google/resolve", params={"name": name, "type": "PTR"}), dict)
    for a in d.get("Answer") or []:
        if a.get("type") == 12:
            host = a["data"].rstrip(".").lower()
            ctx.add("Hostname", host, "Reverse DNS zone", authoritative=True, pivot={"type": "domain", "value": host})


@source("ipinfo.io", "ip", "B")
async def ipinfo(ctx, ip):
    d = await ctx.get(f"https://ipinfo.io/{ip}/json")
    if d is None:
        return
    expect(d, dict)
    link, note = f"https://ipinfo.io/{ip}", GEO_NOTE
    if d.get("anycast"):
        note = "Anycast: this address is served from many places at once, so a single location is not meaningful."
        ctx.add("Anycast", "yes", "ipinfo.io", link=link)
    lat, lon = map(float, d["loc"].split(",")) if d.get("loc") else (None, None)
    ctx.add("Located in country", d.get("country"), "ipinfo.io", single=True, note=note, link=link, lat=lat, lon=lon)
    ctx.add("Located in city", d.get("city"), "ipinfo.io", single=True, note=note, link=link)
    asn, _, holder = (d.get("org") or "").partition(" ")
    ctx.add("Announced by AS", asn, None, single=True, link=link,
            note="ipinfo.io does not state its routing source, so it does not count as an independent origin.")
    ctx.add("AS holder", holder, "ipinfo.io", link=link)
    ctx.add("Hostname", (d.get("hostname") or "").lower(), "Reverse DNS zone", link=link)


@source("ipwho.is", "ip", "C")
async def ipwhois(ctx, ip):
    d = expect(await ctx.get(f"https://ipwho.is/{ip}"), dict)
    if not d.get("success"):
        raise SourceError(str(d.get("message") or "lookup failed"))
    note = "ipwho.is does not state its upstream data, so it does not count as an independent origin."
    ctx.add("Located in country", d.get("country_code"), None, single=True, note=note,
            lat=d.get("latitude"), lon=d.get("longitude"))
    ctx.add("Located in city", d.get("city"), None, single=True, note=note)
    asn = (d.get("connection") or {}).get("asn")
    ctx.add("Announced by AS", f"AS{asn}" if asn else None, None, single=True, note=note)


@source("Shodan InternetDB", "ip", "B")
async def internetdb(ctx, ip):
    if ":" in ip:
        raise NotApplicable("covers IPv4 only")
    d = await ctx.get(f"https://internetdb.shodan.io/{ip}")
    if d is None:
        return
    expect(d, dict)
    link = f"https://www.shodan.io/host/{ip}"
    for p in d.get("ports") or []:
        ctx.add("Open port", p, "Shodan scans", link=link, note="From Shodan's own scans; this app did not touch the host.")
    for h in d.get("hostnames") or []:
        ctx.add("Hostname", h.lower(), None, link=link, pivot={"type": "domain", "value": h.lower()},
                note="Shodan takes many hostnames from reverse DNS, so it does not count as independent.")
    for v in d.get("vulns") or []:
        ctx.add("Possible vulnerability", v, "Shodan scans", link=link, pivot={"type": "cve", "value": v},
                note="Inferred from version banners, not tested.")


PUBLIC_LIST = "nothing about the target (downloads a public list)"


@source("Tor Project", "ip", "A", sends=PUBLIC_LIST)
async def tor(ctx, ip):
    if ip in (await ctx.feed("https://check.torproject.org/torbulkexitlist", ttl=3600)).decode().split():
        ctx.add("Tor exit node", "yes", "Tor Project", single=True, authoritative=True,
                note="Traffic from here belongs to unknown Tor users, not to the operator.")


@source("Spamhaus DROP", "ip", "A", sends=PUBLIC_LIST)
async def drop(ctx, ip):
    addr = ipaddress.ip_address(ip)
    body = await ctx.feed(f"https://www.spamhaus.org/drop/drop_v{addr.version}.json")
    for line in body.decode().splitlines():
        row = json.loads(line)
        if row.get("cidr") and addr in ipaddress.ip_network(row["cidr"]):
            ctx.add("Blocklisted by", f"Spamhaus DROP ({row['cidr']}, {row.get('sblid')})", "Spamhaus", authoritative=True)


@source("Feodo Tracker", "ip", "A", sends=PUBLIC_LIST)
async def feodo(ctx, ip):
    for row in json.loads(await ctx.feed("https://feodotracker.abuse.ch/downloads/ipblocklist.json")):
        if row.get("ip_address") == ip:
            ctx.add("Blocklisted by", f"Feodo Tracker: {row.get('malware')} botnet server ({row.get('status')})",
                    "abuse.ch", authoritative=True,
                    note=f"First seen {row.get('first_seen')}, last online {row.get('last_online')}.")


@source("GreyNoise", "ip", "B")
async def greynoise(ctx, ip):
    if ":" in ip:
        raise NotApplicable("covers IPv4 only")
    d = await ctx.get(f"https://api.greynoise.io/v3/community/{ip}")
    if d is None:
        return
    link = expect(d, dict).get("link") or ""
    if d.get("noise"):
        ctx.add("Scans the internet", f"yes ({d.get('classification')})", "GreyNoise sensors", link=link)
    if d.get("riot"):
        ctx.add("Known common service", d.get("name"), "GreyNoise sensors", link=link)


@source("AbuseIPDB", "ip", "C", key="ABUSEIPDB_API_KEY")
async def abuseipdb(ctx, ip):
    d = expect(await ctx.get("https://api.abuseipdb.com/api/v2/check", params={"ipAddress": ip, "maxAgeInDays": 90},
                             headers={"Key": key("ABUSEIPDB_API_KEY"), "Accept": "application/json"}), dict)["data"]
    if d.get("totalReports"):
        ctx.add("Abuse reports (90 days)", f"{d['totalReports']} reports, confidence {d['abuseConfidenceScore']}%",
                "AbuseIPDB users", link=f"https://www.abuseipdb.com/check/{ip}", note="Crowd-sourced; anyone can file a report.")


ATTACKS = "Networks change hands and infected machines get cleaned up, so check the date and look for other signs."


@source("SANS Internet Storm Center", "ip", "B")
async def sans_isc(ctx, ip):
    d = expect(await ctx.get(f"https://isc.sans.edu/api/ip/{ip}", params={"json": ""}), dict).get("ip") or {}
    link = f"https://isc.sans.edu/ipinfo/{ip}"
    if int(d.get("attacks") or 0) > 0:
        ctx.add("Reported attacking others", "yes", "DShield sensors", link=link,
                note=f"{d.get('attacks')} targets reported, last on {d.get('maxdate')}. {ATTACKS}")
    ctx.add("Analyst comment", d.get("comment"), "SANS ISC", link=link)


@source("blocklist.de", "ip", "B", sends=PUBLIC_LIST)
async def blocklist_de(ctx, ip):
    if ip in (await ctx.feed("https://lists.blocklist.de/lists/all.txt", ttl=3600)).decode().split():
        ctx.add("Reported attacking others", "yes", "blocklist.de servers", note=f"Reported in the last 48 hours. {ATTACKS}",
                link="https://www.blocklist.de/en/search.html")


@source("CINS Army list", "ip", "B", sends=PUBLIC_LIST)
async def cins(ctx, ip):
    if ip in (await ctx.feed("https://cinsscore.com/list/ci-badguys.txt", ttl=3600)).decode().split():
        ctx.add("Reported attacking others", "yes", "CINS sensors", note=ATTACKS, link="https://cinsscore.com/")


@source("Tranco ranking", "domain", "B")
async def tranco(ctx, domain):
    ranks = expect(await ctx.get(f"https://tranco-list.eu/api/ranks/domain/{domain}"), dict).get("ranks") or []
    if ranks:
        ctx.add("Popularity rank", f"{ranks[0]['rank']:,} worldwide on {ranks[0]['date']}", "Tranco", single=True,
                link="https://tranco-list.eu/", note="Popular sites can still be hacked, and new or local sites are often unranked.")


@source("Cloudflare security DNS", "domain", "B")
async def cloudflare_security(ctx, domain):
    d = expect(await ctx.get("https://security.cloudflare-dns.com/dns-query", params={"name": domain, "type": "A"},
                             headers={"accept": "application/dns-json"}), dict)
    if any(a.get("data") == "0.0.0.0" for a in d.get("Answer") or []):  # noqa: S104  (this is Cloudflare's "blocked" answer)
        ctx.add("Flagged as dangerous", "yes", "Cloudflare", note="Cloudflare's malware-blocking resolver refuses this name.")


@source("OpenPhish", "domain", "B", sends=PUBLIC_LIST)
async def openphish(ctx, domain):
    feed = (await ctx.feed("https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt", ttl=3600)).decode()
    hosts = [line.split("/")[2].split(":")[0].lower() for line in feed.split() if line.count("/") >= 2]
    if any(h == domain or h.endswith("." + domain) for h in hosts):
        ctx.add("Flagged as dangerous", "yes", "OpenPhish",
                note="A phishing page was hosted here. On shared hosting that may be one customer, not the whole site.")


# --- networks (AS numbers) ----------------------------------------------------
@source("RDAP (AS registry)", "asn", "A")
async def rdap_asn(ctx, asn):
    d = await ctx.get(f"https://rdap.org/autnum/{asn[2:]}")
    if d is None:
        return
    link = f"https://rdap.org/autnum/{asn[2:]}"
    ctx.add("Network name", expect(d, dict).get("name"), REGISTRY, single=True, authoritative=True, link=link)
    for e in d.get("entities") or []:
        if "registrant" in (e.get("roles") or []):
            ctx.add("Registered to", _vcard(e, "fn"), REGISTRY, authoritative=True, link=link)
        for sub in [e, *(e.get("entities") or [])]:
            if "abuse" in (sub.get("roles") or []):
                ctx.add("Abuse contact", _vcard(sub, "email"), REGISTRY, authoritative=True, link=link)


@source("RIPEstat (networks)", "asn", "A")
async def ripestat_asn(ctx, asn):
    base, link = "https://stat.ripe.net/data", f"https://stat.ripe.net/{asn}"
    d = expect(await ctx.get(f"{base}/as-overview/data.json", params={"resource": asn}), dict)["data"]
    ctx.add("Holder", d.get("holder"), REGISTRY, link=link)
    ctx.add("Active on the internet", "yes" if d.get("announced") else "no", "RIPE route collectors", single=True, link=link)
    p = expect(await ctx.get(f"{base}/announced-prefixes/data.json", params={"resource": asn}), dict)["data"].get("prefixes") or []
    ctx.add("Address ranges announced", f"{len(p):,}", "RIPE route collectors", single=True, link=link)


@source("PeeringDB", "asn", "B")
async def peeringdb(ctx, asn):
    d = await ctx.get("https://www.peeringdb.com/api/net", params={"asn": asn[2:]})
    for n in (expect(d, dict).get("data") or []) if d else []:
        link = f"https://www.peeringdb.com/net/{n['id']}"
        ctx.add("Registered to", n.get("name"), "PeeringDB (network's own entry)", link=link)
        ctx.add("Kind of network", n.get("info_type"), "PeeringDB (network's own entry)", link=link)
        host = (n.get("website") or "").split("//")[-1].split("/")[0].removeprefix("www.")
        ctx.add("Official website", host, "PeeringDB (network's own entry)", link=link,
                pivot={"type": "domain", "value": host} if host else None)
