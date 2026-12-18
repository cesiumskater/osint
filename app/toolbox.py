"""Reads toolbox.txt and refuses anything that is not free."""
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

ACCESS = {"open": "free, no account", "account": "free account", "limited": "free, with limits"}
# Sites whose useful part costs money.
PAID_SITES = ("whoxy.com", "pacer.uscourts.gov", "pcl.uscourts.gov", "dehashed.com", "intelx.io", "whitepages.com", "intelius.com",
              "spokeo.com", "beenverified.com", "truthfinder.com", "ancestry.com", "newspapers.com", "carfax.com", "autocheck.com",
              "clearvin.com", "hunter.io", "domaintools.com", "domainiq.com", "pimeyes.com", "facecheck.id", "geoguessr.com",
              "publicdata.com", "lexisnexis.com", "tlo.com", "pipl.com", "recordedfuture.com", "maltego.com", "planetlabs.com")


def parse(text: str) -> list[dict]:
    groups = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("# "):
            continue
        if line.startswith("## "):
            name, types = (p.strip() for p in line[3:].split("|"))
            groups.append({"group": name, "types": [] if types == "-" else types.split(), "note": "", "tools": []})
            continue
        if line.startswith("! "):
            groups[-1]["note"] = line[2:]
            continue
        parts = [p.strip() for p in line.split(" | ")]
        if len(parts) != 5:
            raise ValueError(f"toolbox.txt line {number}: expected 5 parts, found {len(parts)}")
        name, access, url, template, note = parts
        host = urlsplit(url).hostname or ""
        if access not in ACCESS:
            raise ValueError(f"toolbox.txt line {number}: access must be one of {', '.join(ACCESS)}")
        if any(host == p or host.endswith("." + p) for p in PAID_SITES):
            raise ValueError(f"toolbox.txt line {number}: {host} is a paid site")
        groups[-1]["tools"].append({"name": name, "access": ACCESS[access], "url": url, "note": note,
                                    "template": template if "{q}" in template else None})
    return groups


@lru_cache
def load() -> list[dict]:
    return parse((Path(__file__).parent / "toolbox.txt").read_text(encoding="utf-8"))
