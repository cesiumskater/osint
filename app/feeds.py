"""Map layers. Each event carries its sources and time, and matching events from two agencies are merged."""
import asyncio
import csv
import io
import json
import math
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

from . import config, net
from .db import now
from .net import SourceError

USGS = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"
EMSC = "https://www.seismicportal.eu/fdsnws/event/1/query?limit=300&format=json&minmag=2.5"
EONET = "https://eonet.gsfc.nasa.gov/api/v3/events?status=open&limit=400"
MATCH_KM, MATCH_SECONDS = 100, 60


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))


def merge_quakes(usgs, emsc):
    """Pair reports of the same quake (within 100 km and 60 s). Each EMSC report is used at most once."""
    left, out = list(emsc), []
    for q in usgs:
        near = [e for e in left if abs(e["ts"] - q["ts"]) <= MATCH_SECONDS and km(q, e) <= MATCH_KM]
        if near:
            e = min(near, key=lambda x: (abs(x["ts"] - q["ts"]), km(q, x)))
            left.remove(e)
            out.append({**q, "sources": ["USGS", "EMSC"], "status": "CORROBORATED",
                        "detail": f"USGS magnitude {q['mag']}, EMSC magnitude {e['mag']}"})
        else:
            out.append({**q, "sources": ["USGS"], "status": "LEAD", "detail": f"USGS magnitude {q['mag']}"})
    out += [{**e, "sources": ["EMSC"], "status": "LEAD", "detail": f"EMSC magnitude {e['mag']}"} for e in left]
    return out


def _iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds")


async def quakes(client):
    got = await asyncio.gather(net.feeds.get(client, USGS, 120, 20), net.feeds.get(client, EMSC, 120, 20), return_exceptions=True)
    lists, warnings = [], []
    for name, res in zip(("USGS", "EMSC"), got):
        rows = []
        if isinstance(res, Exception):
            warnings.append(f"{name} is unavailable, so quakes cannot be cross-checked")
        else:
            for f in json.loads(res[0])["features"]:
                p, (lon, lat, *_) = f["properties"], f["geometry"]["coordinates"]
                ts = p["time"] / 1000 if name == "USGS" else datetime.fromisoformat(p["time"]).timestamp()
                if p.get("mag") is None or datetime.now(timezone.utc).timestamp() - ts > 86400:
                    continue
                rows.append({"lat": lat, "lon": lon, "ts": ts, "time": _iso(ts), "mag": round(p["mag"], 1),
                             "title": f"M{p['mag']:.1f} {p.get('place') or p.get('flynn_region', '').title()}",
                             "link": p.get("url") or f"https://www.seismicportal.eu/eventdetails.html?unid={p.get('unid')}"})
        lists.append(rows)
    if len(warnings) == 2:
        raise SourceError("USGS and EMSC are both unavailable")
    return merge_quakes(*lists), warnings


async def events(client):
    body, _ = await net.feeds.get(client, EONET, 1800, 30)
    out = []
    for e in json.loads(body)["events"]:
        points = [g for g in e.get("geometry") or [] if g.get("type") == "Point"]
        if points:
            g = points[-1]
            out.append({"lat": g["coordinates"][1], "lon": g["coordinates"][0], "time": g["date"], "title": e["title"],
                        "detail": ", ".join(c["title"] for c in e["categories"]), "status": "LEAD",
                        "sources": sorted({s["id"] for s in e.get("sources") or []}) or ["NASA EONET"],
                        "link": next((s["url"] for s in e.get("sources") or []), e["link"])})
    return out, ["Showing the 400 most recent; older open events are left out"] * (len(out) >= 390)


async def fires(client):
    if not config.key("FIRMS_MAP_KEY"):
        raise SourceError("needs FIRMS_MAP_KEY (free from NASA)")
    url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{config.key('FIRMS_MAP_KEY')}/VIIRS_SNPP_NRT/world/1"
    body, _ = await net.feeds.get(client, url, 1800, 45)
    rows = list(csv.DictReader(io.StringIO(body.decode())))
    if rows and "latitude" not in rows[0]:
        raise SourceError("FIRMS refused the key")
    rows = sorted((r for r in rows if r.get("confidence") == "h"), key=lambda r: -float(r["frp"] or 0))
    return [{"lat": float(r["latitude"]), "lon": float(r["longitude"]), "status": "LEAD", "sources": ["NASA FIRMS"],
             "time": f"{r['acq_date']}T{r['acq_time'].zfill(4)[:2]}:{r['acq_time'].zfill(4)[2:]}:00Z", "title": "Heat detection",
             "detail": f"{r['frp']} MW, high confidence. Can be industrial heat, not only fire.",
             "link": "https://firms.modaps.eosdis.nasa.gov/map/"} for r in rows[:1500]], ["Showing the 1,500 strongest"] * (len(rows) > 1500)


async def aircraft(client, lat, lon, nm):
    """Live positions near a point, from two volunteer receiver networks."""
    urls = {"adsb.lol": f"https://api.adsb.lol/v2/lat/{lat:.3f}/lon/{lon:.3f}/dist/{nm}",
            "adsb.fi": f"https://opendata.adsb.fi/api/v3/lat/{lat:.3f}/lon/{lon:.3f}/dist/{nm}"}

    async def one(url):
        status, body, _ = await net.fetch(client, "GET", url, timeout=15)
        if status != 200:
            raise SourceError(f"HTTP {status}")
        return json.loads(body).get("ac") or []

    got = await asyncio.gather(*(one(u) for u in urls.values()), return_exceptions=True)
    merged, warnings = {}, []
    for name, res in zip(urls, got):
        if isinstance(res, Exception):
            warnings.append(f"{name} is unavailable ({res or type(res).__name__})")
            continue
        for a in res:
            if a.get("lat") is None or a.get("hex") is None:
                continue
            item = merged.setdefault(a["hex"], {
                "lat": a["lat"], "lon": a["lon"], "time": now(), "track": a.get("track"), "sources": [], "status": "LEAD",
                "title": (a.get("flight") or "").strip() or a.get("r") or a["hex"], "link": f"https://globe.adsb.fi/?icao={a['hex']}",
                "detail": f"{a.get('t') or 'type unknown'}, registration {a.get('r') or 'unknown'}, altitude {a.get('alt_baro', 'unknown')} ft, "
                          f"position {round(a.get('seen_pos') or 0)} s old"})
            item["sources"].append(name)
    if len(warnings) == 2:
        raise SourceError("both aircraft networks are unavailable")
    return list(merged.values()), warnings


LAYERS = {"quakes": quakes, "events": events, "fires": fires}


def _inner(node, name):
    """Text of a child element, ignoring its XML namespace."""
    return next((c.text or "" for c in node.iter() if c.tag.rsplit("}", 1)[-1] == name), "")


async def disasters(client):
    body, _ = await net.feeds.get(client, "https://www.gdacs.org/xml/rss.xml", 900, 30)
    out = []
    for i in ElementTree.fromstring(body).iter("item"):
        if _inner(i, "iscurrent") == "true" and _inner(i, "lat"):
            out.append({"lat": float(_inner(i, "lat")), "lon": float(_inner(i, "long")), "title": _inner(i, "title")[:160],
                        "time": parsedate_to_datetime(_inner(i, "pubDate")).isoformat(), "status": "LEAD", "sources": ["GDACS"],
                        "detail": f"{_inner(i, 'alertlevel')} alert. {_inner(i, 'severity')}",
                        "link": _inner(i, "link").replace("http://", "https://")})
    return out, []


async def weather(client):
    body, _ = await net.feeds.get(client, "https://api.weather.gov/alerts/active?severity=Extreme,Severe", 300, 30)
    features, out = json.loads(body)["features"], []
    for f in features:
        if (f.get("geometry") or {}).get("type") == "Polygon":
            ring, p = f["geometry"]["coordinates"][0], f["properties"]
            out.append({"lat": sum(c[1] for c in ring) / len(ring), "lon": sum(c[0] for c in ring) / len(ring), "time": p["sent"],
                        "title": p["event"], "detail": p.get("headline") or p.get("areaDesc"), "status": "LEAD",
                        "sources": ["US National Weather Service"], "link": "https://www.weather.gov/alerts"})
    left = len(features) - len(out)
    return out, [f"{left} more alerts cover whole zones and have no map outline"] * bool(left)


LAYERS |= {"disasters": disasters, "weather": weather}
