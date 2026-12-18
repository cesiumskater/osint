"""Aircraft, crypto addresses, vehicles, devices, phone numbers and places."""
import csv
import io
import json
import re

import phonenumbers
from phonenumbers import carrier, geocoder

from ..targets import vin_check_digit_ok
from .base import NotApplicable, SourceError, expect, source

OWNER = "The registered owner is often a trust or leasing company, and says nothing about who is on board."
SHARED = "adsbdb and hexdb.io may share upstream data, so check the national aircraft register before relying on this."


@source("adsbdb", "aircraft", "C")
async def adsbdb(ctx, value):
    d = await ctx.get(f"https://api.adsbdb.com/v0/aircraft/{value}")
    if d is None:
        return
    r = expect(d, dict).get("response")
    if not isinstance(r, dict):
        return
    a = r["aircraft"]
    _aircraft(ctx, None, a.get("registration"), a.get("mode_s"), a.get("icao_type"), a.get("manufacturer"), a.get("registered_owner"))
    ctx.add("Country of registration", a.get("registered_owner_country_iso_name"), None, single=True, note=SHARED)


@source("hexdb.io", "aircraft", "C")
async def hexdb(ctx, value):
    if not re.fullmatch(r"[0-9A-F]{6}", value):
        found = str(await ctx.get("https://hexdb.io/reg-hex", params={"reg": value}) or "").strip()
        if not re.fullmatch(r"[0-9A-Fa-f]{6}", found):
            return
        value = found
    d = await ctx.get(f"https://hexdb.io/api/v1/aircraft/{value.lower()}")
    if d is None or expect(d, dict).get("status") == "404":
        return
    _aircraft(ctx, None, d.get("Registration"), d.get("ModeS"), d.get("ICAOTypeCode"), d.get("Manufacturer"), d.get("RegisteredOwners"))


def _aircraft(ctx, origin, registration, icao, type_code, maker, owner):
    ctx.add("Registration", registration, origin, single=True, note=SHARED)
    ctx.add("ICAO hex code", (icao or "").upper(), origin, single=True, note=SHARED)
    ctx.add("Type code", type_code, origin, single=True, note=SHARED)
    ctx.add("Manufacturer", maker, origin, single=True, note=SHARED)
    ctx.add("Registered owner", owner, origin, single=True, note=f"{OWNER} {SHARED}",
            pivot={"type": "company", "value": owner} if re.search(r"\b(llc|inc|ltd|corp|trust|bank|co)\b", owner or "", re.I) else None)


async def _esplora(ctx, address, api, site):
    if address.startswith("0x"):
        raise NotApplicable("covers Bitcoin only")
    c = expect(await ctx.get(f"{api}/address/{address}"), dict)["chain_stats"]
    opts = dict(single=True, authoritative=True, link=f"{site}/address/{address}")
    ctx.add("Balance", f"{(c['funded_txo_sum'] - c['spent_txo_sum']) / 1e8:.8f} BTC", "Bitcoin blockchain", **opts)
    ctx.add("Total received", f"{c['funded_txo_sum'] / 1e8:.8f} BTC", "Bitcoin blockchain", **opts)
    ctx.add("Transactions", c["tx_count"], "Bitcoin blockchain", **opts)


@source("mempool.space", "crypto", "A")
async def mempool(ctx, address):
    await _esplora(ctx, address, "https://mempool.space/api", "https://mempool.space")


@source("Blockstream", "crypto", "A")
async def blockstream(ctx, address):
    await _esplora(ctx, address, "https://blockstream.info/api", "https://blockstream.info")


async def _ethereum(ctx, address, node):
    if not address.startswith("0x"):
        raise NotApplicable("covers Ethereum only")

    async def call(method):
        d = expect(await ctx.get(node, method="POST", json={
            "jsonrpc": "2.0", "id": 1, "method": method, "params": [address, "latest"]}), dict)
        if "result" not in d:
            raise SourceError("the node returned an error")
        return d["result"]

    opts = dict(single=True, authoritative=True, link=f"https://etherscan.io/address/{address}")
    ctx.add("Balance", f"{int(await call('eth_getBalance'), 16) / 1e18:.6f} ETH", "Ethereum blockchain", **opts)
    ctx.add("Transactions sent", int(await call("eth_getTransactionCount"), 16), "Ethereum blockchain", **opts)
    ctx.add("Has contract code", "no" if await call("eth_getCode") in ("0x", "0x0") else "yes", "Ethereum blockchain", **opts)


@source("PublicNode", "crypto", "A")
async def publicnode(ctx, address):
    await _ethereum(ctx, address, "https://ethereum-rpc.publicnode.com")


@source("dRPC", "crypto", "A")
async def drpc(ctx, address):
    await _ethereum(ctx, address, "https://eth.drpc.org")


@source("Ransomwhere", "crypto", "B", sends="nothing about the target (downloads a public list)")
async def ransomwhere(ctx, address):
    for r in json.loads(await ctx.feed("https://api.ransomwhe.re/export", ttl=24 * 3600))["result"]:
        if r["address"].casefold() == address.casefold():
            ctx.add("Reported ransomware payments", r.get("family") or "yes", "Ransomwhere", link="https://ransomwhe.re/",
                    note="Crowd-sourced and reviewed. Criminals also pass funds through innocent services.")


# --- vehicles and devices ---------------------------------------------------------
@source("VIN check digit", "vin", "A", sends="nothing (worked out on your computer)")
async def vin_digit(ctx, vin):
    ok = vin_check_digit_ok(vin)
    ctx.add("Check digit", "valid" if ok else "does not match", "VIN arithmetic", single=True, authoritative=True,
            note="" if ok else "Often a typing mistake. Vehicles built for markets outside North America may not use one.")


@source("NHTSA", "vin", "A")
async def nhtsa(ctx, vin):
    d = expect(await ctx.get(f"https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/{vin}", params={"format": "json"}), dict)
    v, opts = (d.get("Results") or [{}])[0], dict(single=True, authoritative=True, link="https://vpic.nhtsa.dot.gov/decoder/")
    origin = "Manufacturer filings (NHTSA)"
    if not v.get("Make"):
        return
    for claim, field in (("Make", "Make"), ("Model", "Model"), ("Model year", "ModelYear"), ("Trim", "Trim"), ("Body", "BodyClass"),
                         ("Fuel", "FuelTypePrimary"), ("Manufacturer", "Manufacturer")):
        ctx.add(claim, v.get(field), origin, **opts)
    ctx.add("Built in", ", ".join(v[k].title() for k in ("PlantCity", "PlantState", "PlantCountry") if v.get(k)), origin, **opts)
    if v.get("Model") and v.get("ModelYear"):
        r = await ctx.get("https://api.nhtsa.gov/recalls/recallsByVehicle", missing=(400, 404),
                          params={"make": v["Make"], "model": v["Model"], "modelYear": v["ModelYear"]})
        for x in ((r or {}).get("results") or [])[:15]:
            ctx.add("Recall for this model", f"{x.get('NHTSACampaignNumber')}: {x.get('Component')}", "NHTSA recalls", authoritative=True,
                    link="https://www.nhtsa.gov/recalls", note="Covers the model in general, not this exact vehicle.")


@source("IEEE registry", "mac", "A", sends="nothing about the target (downloads a public list)")
async def ieee(ctx, mac):
    if int(mac[1], 16) & 2:
        ctx.add("Randomized address", "yes", "MAC address format", single=True, authoritative=True,
                note="Phones make these up for privacy. It has no maker and cannot be traced to one.")
        return
    text = (await ctx.feed("https://standards-oui.ieee.org/oui/oui.csv", ttl=7 * 24 * 3600)).decode("utf-8", "replace")
    prefix = mac.replace(":", "")[:6]
    for r in csv.DictReader(io.StringIO(text)):
        if r["Assignment"] == prefix:
            ctx.add("Network chip maker", r["Organization Name"], "IEEE", authoritative=True, link="https://standards-oui.ieee.org/",
                    note="The maker of the network part, which may differ from the brand on the device.")


# --- phone numbers and places ------------------------------------------------------
@source("Numbering plan", "phone", "A", sends="nothing (worked out on your computer)")
async def numbering_plan(ctx, number):
    n, plan = phonenumbers.parse(number, None), "National numbering plans (libphonenumber)"
    ctx.add("Valid number", "yes" if phonenumbers.is_valid_number(n) else "no", plan, single=True, authoritative=True,
            note="Valid means the number fits the plan, not that anyone uses it.")
    kinds = {0: "landline", 1: "mobile", 2: "landline or mobile", 3: "toll-free", 4: "premium rate", 6: "internet phone (VoIP)"}
    ctx.add("Line type", kinds.get(phonenumbers.number_type(n)), plan, single=True)
    ctx.add("Numbering area", geocoder.description_for_number(n, "en"), plan, single=True,
            note="Where the number was issued. People keep numbers when they move, so this is not where someone is.")
    ctx.add("Country", phonenumbers.region_code_for_number(n), plan, single=True)
    ctx.add("Original carrier", carrier.name_for_number(n, "en"), plan, single=True, note="Numbers can move to another carrier.")


def _coords(place):
    return tuple(map(float, place.split(",")))


@source("OpenStreetMap", "place", "B")
async def openstreetmap(ctx, place):
    lat, lon = _coords(place)
    d = expect(await ctx.get("https://nominatim.openstreetmap.org/reverse", params={"lat": lat, "lon": lon, "format": "jsonv2"}), dict)
    if d.get("error"):
        return
    a, link = d.get("address") or {}, f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=17/{lat}/{lon}"
    ctx.add("Nearest address", d.get("display_name"), "OpenStreetMap", link=link, lat=lat, lon=lon,
            note="The closest mapped feature, not proof that anything happened there.")
    ctx.add("In country", (a.get("country_code") or "").upper(), "OpenStreetMap", single=True, link=link)


@source("BigDataCloud", "place", "C")
async def bigdatacloud(ctx, place):
    lat, lon = _coords(place)
    d = expect(await ctx.get("https://api.bigdatacloud.net/data/reverse-geocode-client", params={"latitude": lat, "longitude": lon}), dict)
    ctx.add("In country", d.get("countryCode"), None, single=True, note="BigDataCloud blends several maps, so it does not count as independent.")


@source("Wikipedia nearby", "place", "C")
async def wikipedia_nearby(ctx, place):
    lat, lon = _coords(place)
    d = expect(await ctx.get("https://en.wikipedia.org/w/api.php", params={
        "action": "query", "list": "geosearch", "gscoord": f"{lat}|{lon}", "gsradius": 2000, "gslimit": 10, "format": "json"}), dict)
    for p in (d.get("query") or {}).get("geosearch") or []:
        ctx.add("Landmark nearby", f"{p['title']} ({p['dist']:.0f} m)", "Wikipedia", link=f"https://en.wikipedia.org/?curid={p['pageid']}")


@source("Open-Meteo", "place", "B")
async def open_meteo(ctx, place):
    lat, lon = _coords(place)
    d = expect(await ctx.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": lat, "longitude": lon, "current": "temperature_2m,cloud_cover,wind_speed_10m", "daily": "sunrise,sunset",
        "forecast_days": 1, "timezone": "auto"}), dict)
    c, link = d.get("current") or {}, "https://open-meteo.com/en/docs/historical-weather-api"
    ctx.add("Time zone", d.get("timezone"), "Open-Meteo", single=True, link=link)
    ctx.add("Elevation", f"{d.get('elevation'):.0f} m" if d.get("elevation") is not None else None, "Open-Meteo", single=True, link=link)
    if c:
        ctx.add("Weather now", f"{c.get('temperature_2m')} °C, {c.get('cloud_cover')}% cloud, wind {c.get('wind_speed_10m')} km/h",
                "Open-Meteo", link=link, note="Compare past weather with a photo's sky by using the historical data link.")
    sun = d.get("daily") or {}
    if sun.get("sunrise"):
        ctx.add("Daylight today", f"{sun['sunrise'][0][-5:]} to {sun['sunset'][0][-5:]} local time", "Open-Meteo", link=link,
                note="Shadows before sunrise or after sunset mean a photo's claimed time is wrong.")
