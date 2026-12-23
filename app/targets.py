"""Recognise, validate and normalise what the user typed, and check it against a case's scope."""
import hashlib
import ipaddress
import re

import phonenumbers

TYPES = {
    "domain": "Domain", "ip": "IP address", "email": "Email address", "username": "Username",
    "company": "Company", "cve": "CVE", "hash": "File hash", "aircraft": "Aircraft", "crypto": "Crypto address",
    "asn": "Network (AS number)", "phone": "Phone number", "vin": "Vehicle (VIN)", "mac": "MAC address",
    "place": "Place (coordinates)",
}
DOMAIN = re.compile(r"^(?=.{4,253}$)([a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})$")
EMAIL = re.compile(r"^[A-Za-z0-9._%+'-]{1,64}@([^@\s]+)$")
USERNAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,62}[A-Za-z0-9_])?$")
CVE = re.compile(r"^CVE-\d{4}-\d{4,19}$", re.I)
HASH = re.compile(r"^(?:[0-9a-f]{32}|[0-9a-f]{40}|[0-9a-f]{64})$", re.I)
ICAO = re.compile(r"^[0-9a-f]{6}$", re.I)
TAIL = re.compile(r"^(?:N[1-9]\d{0,4}[A-Z]{0,2}|[A-Z]{1,2}-[A-Z0-9]{3,5})$", re.I)
ETH = re.compile(r"^0x[0-9a-f]{40}$", re.I)
BECH32 = re.compile(r"^bc1[02-9ac-hj-np-z]{11,87}$")
LOCAL_SUFFIXES = (".local", ".localhost", ".internal", ".lan", ".home", ".corp", ".onion", ".arpa", ".test", ".invalid")
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


ASN = re.compile(r"^AS\d{1,10}$", re.I)
MAC = re.compile(r"^(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}$|^(?:[0-9a-f]{4}\.){2}[0-9a-f]{4}$", re.I)
PHONE = re.compile(r"^\+[\d\s().-]{7,22}$")
US_PHONE = re.compile(r"^(?:1[\s.-])?\(?([2-9]\d\d)\)?[\s.-]\s?(\d{3})[\s.-](\d{4})$")  # (202) 555-0143, as written in the US and Canada
PLACE = re.compile(r"^(-?\d{1,2}(?:\.\d+)?)\s*[,\s]\s*(-?\d{1,3}(?:\.\d+)?)$")
VIN = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$", re.I)


class BadTarget(ValueError):
    pass


def vin_check_digit_ok(vin: str) -> bool:
    """North American VINs carry a check digit in position 9. Elsewhere it is optional."""
    values = dict(zip("ABCDEFGHJKLMNPRSTUVWXYZ", [1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4, 5, 7, 9, 2, 3, 4, 5, 6, 7, 8, 9], strict=True))
    weights = [8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2]
    total = sum((int(c) if c.isdigit() else values[c]) * w for c, w in zip(vin.upper(), weights, strict=True))
    return vin[8].upper() == "0123456789X"[total % 11]


def _btc_base58(value: str) -> bool:
    if not 26 <= len(value) <= 35 or value[0] not in "13" or any(c not in B58 for c in value):
        return False
    n = 0
    for c in value:
        n = n * 58 + B58.index(c)
    raw = n.to_bytes(25, "big")
    return hashlib.sha256(hashlib.sha256(raw[:21]).digest()).digest()[:4] == raw[21:]


def _domain(value: str) -> str:
    value = re.sub(r"^[a-z]+://", "", value.strip().lower()).split("/")[0].split(":")[0].rstrip(".")
    try:
        value = value.encode("idna").decode()
    except UnicodeError as exc:
        raise BadTarget("That is not a valid domain name.") from exc
    if not DOMAIN.match(value) or value.endswith(LOCAL_SUFFIXES):
        raise BadTarget("Enter a public domain such as example.com.")
    return value


def detect(value: str) -> str:
    v = value.strip()
    try:
        ipaddress.ip_address(v)
        return "ip"
    except ValueError:
        pass
    if CVE.match(v):
        return "cve"
    if ASN.match(v):
        return "asn"
    if MAC.match(v):
        return "mac"
    if PHONE.match(v) or US_PHONE.match(v):
        return "phone"
    if PLACE.match(v):
        return "place"
    if VIN.match(v) and vin_check_digit_ok(v):
        return "vin"
    if HASH.match(v):
        return "hash"
    if ETH.match(v) or BECH32.match(v.lower()) or _btc_base58(v):
        return "crypto"
    if "@" in v and EMAIL.match(v):
        return "email"
    if " " in v:
        return "company"
    if TAIL.match(v):
        return "aircraft"
    try:
        _domain(v)
        return "domain"
    except BadTarget:
        return "username"


def normalise(kind: str, value: str) -> str:
    v = value.strip()
    if not v or len(v) > 255 or any(ord(c) < 32 for c in v):
        raise BadTarget("Enter something to look up.")
    if kind == "domain":
        return _domain(v)
    if kind == "ip":
        try:
            ip = ipaddress.ip_address(v)
        except ValueError as exc:
            raise BadTarget("That is not a valid IP address.") from exc
        if not ip.is_global:
            raise BadTarget("That is a private or reserved address, so public sources know nothing about it.")
        return str(ip)
    if kind == "email":
        m = EMAIL.match(v)
        if not m:
            raise BadTarget("That is not a valid email address.")
        return f"{v.split('@')[0].lower()}@{_domain(m[1])}"
    if kind == "username":
        v = v.lstrip("@")
        if not USERNAME.match(v):
            raise BadTarget("Usernames can use letters, digits, dots, dashes and underscores.")
        return v
    if kind == "cve":
        if not CVE.match(v):
            raise BadTarget("Enter a CVE such as CVE-2021-44228.")
        return v.upper()
    if kind == "hash":
        if not HASH.match(v):
            raise BadTarget("Enter an MD5, SHA-1 or SHA-256 hash.")
        return v.lower()
    if kind == "aircraft":
        if not (ICAO.match(v) or TAIL.match(v)):
            raise BadTarget("Enter a registration (N123AB) or a 6-digit ICAO hex code.")
        return v.upper()
    if kind == "crypto":
        if ETH.match(v) or BECH32.match(v.lower()):
            return v.lower()
        if _btc_base58(v):
            return v
        raise BadTarget("Enter a valid Bitcoin or Ethereum address (the checksum must match).")
    if kind == "asn":
        if not ASN.match(v if v.upper().startswith("AS") else f"AS{v}"):
            raise BadTarget("Enter an AS number such as AS15169.")
        return f"AS{int(v.upper().removeprefix('AS'))}"
    if kind == "mac":
        if not MAC.match(v):
            raise BadTarget("Enter a MAC address such as FC:FB:FB:01:FA:21.")
        digits = re.sub(r"[^0-9a-fA-F]", "", v).upper()
        return ":".join(digits[i:i + 2] for i in range(0, 12, 2))
    if kind == "phone":
        try:
            number = phonenumbers.parse(US_PHONE.sub(r"+1\1\2\3", v), None)
        except phonenumbers.NumberParseException as exc:
            raise BadTarget("Start with + and the country code, such as +1 202 555 0143.") from exc
        if not phonenumbers.is_possible_number(number):
            raise BadTarget("That is not a possible phone number for its country.")
        return phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)
    if kind == "vin":
        if not VIN.match(v):
            raise BadTarget("A VIN has 17 letters and digits, and never uses I, O or Q.")
        return v.upper()
    if kind == "place":
        m = PLACE.match(v)
        if not m or abs(float(m[1])) > 90 or abs(float(m[2])) > 180:
            raise BadTarget("Enter latitude and longitude, such as 48.8584, 2.2945.")
        return f"{float(m[1]):.5f},{float(m[2]):.5f}"
    if kind == "company":
        if len(v) < 2:
            raise BadTarget("Enter a company name.")
        return re.sub(r"\s+", " ", v)
    raise BadTarget("Unknown lookup type.")


def in_scope(scope: str, kind: str, target: str) -> bool:
    """Scope is one entry per line: a domain (covers subdomains), a CIDR range, or an exact value.
    An empty scope means no limits were recorded."""
    entries = [line.strip() for line in scope.splitlines() if line.strip()]
    if not entries:
        return True
    host = target.split("@")[1] if kind == "email" else target if kind == "domain" else None
    for entry in entries:
        e = entry.casefold()
        if e == target.casefold():
            return True
        if host and (host == e.removeprefix("*.") or host.endswith("." + e.removeprefix("*."))):
            return True
        if kind == "ip":
            try:
                if ipaddress.ip_address(target) in ipaddress.ip_network(entry, strict=False):
                    return True
            except ValueError:
                continue
    return False
