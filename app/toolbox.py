"""Reads the toolbox/ and education/ folders: Markdown tables, one row per tool. toolbox/README.md explains the format.

The folders are the menu. Each area is a folder, each category a file, each sub-category a heading with a table under it.
"""
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from .targets import TYPES

ROOT = Path(__file__).parent.parent
FREE = ("free", "free account")
PAID = ("(paid tool)", "(paid)")  # tools, then courses and books. No prices anywhere: they go stale.
COINS = ("bitcoin", "ethereum")  # for a tool that takes only one of the two. Those that take both say "crypto".
# Sites whose useful part costs money. They may be listed, but never as free.
PAID_SITES = ("whoxy.com", "pacer.uscourts.gov", "pcl.uscourts.gov", "dehashed.com", "whitepages.com", "intelius.com", "spokeo.com",
              "beenverified.com", "truthfinder.com", "ancestry.com", "newspapers.com", "carfax.com", "autocheck.com", "clearvin.com",
              "domaintools.com", "domainiq.com", "geoguessr.com", "publicdata.com", "lexisnexis.com", "lexisnexisrisk.com", "tlo.com",
              "pipl.com", "recordedfuture.com", "planet.com", "planetlabs.com", "securitytrails.com")
# Never listed, free or not: face search identifies strangers without consent.
REFUSED = ("pimeyes.com", "facecheck.id")

LINK = re.compile(r'(\*\*)?\[([^\]]+)\]\((\S+?)(?: "([^"]*)")?\)(\*\*)?')
HIDDEN = re.compile(r"\s*<!--(.*?)-->")
TAKES = re.compile(r"([a-z, ]*)(?:`([^`]+)`)?")


def slug(title: str) -> str:
    """The same anchor GitHub makes from a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def _on(host: str, sites: tuple) -> bool:
    return any(host == s or host.endswith("." + s) for s in sites)


def _tool(cells: list[str]) -> dict:
    link = LINK.fullmatch(cells[0])
    if len(cells) not in (3, 4) or not link:  # courses have three columns, tools have four
        raise ValueError("expected | [Name](address) | access | what it gives you | use it to |")
    bold, name, url, words, _ = link.groups()
    access, note, use = (*cells[1:], "")[:3]
    takes, use = " ".join(HIDDEN.findall(use)), HIDDEN.sub("", use)
    parts = urlsplit(url)
    host = parts.hostname or ""
    if access not in FREE + PAID:
        raise ValueError(f"{name}: access must be one of {'; '.join(FREE + PAID)}")
    if parts.scheme != "https" or not note or (len(cells) == 4 and not use):
        raise ValueError(f"{name}: needs an https address, a note and a use")
    if _on(host, REFUSED):
        raise ValueError(f"{name}: {host} is never listed")
    if _on(host, PAID_SITES) and access in FREE:
        raise ValueError(f"{name}: {host} charges for access, so mark it {PAID[0]}")
    # "ip, domain `https://...{q}` email": the address opens with an ip or a domain filled in, and email is pasted by hand.
    types, links = [], {}
    for kinds, address in TAKES.findall(takes):
        kinds = [k.strip() for k in kinds.split(",") if k.strip()]
        if not set(kinds) <= {*TYPES, *COINS}:
            raise ValueError(f"{name}: a tool can take {', '.join((*TYPES, *COINS))}")
        if address and not (kinds and address.startswith("https://") and "{q}" in address):
            raise ValueError(f"{name}: a fill-in address follows the kinds it takes, is https and contains {{q}}")
        types += kinds
        links.update(dict.fromkeys(kinds, address) if address else {})
    # Free with a lot of data, paid with a lot, free with some, paid with some. Used for order only, never shown.
    rank = (0 if bold else 2) + (access in PAID)
    return {"name": name, "url": url, "access": access, "note": note, "use": use, "links": links, "types": types, "words": words or "", "rank": rank}


def parse(text: str, where: str = "") -> dict:
    """Reads one category file."""
    page = {"title": "", "note": "", "caution": "", "see": [], "groups": []}
    for number, raw in enumerate(text.splitlines(), 1):
        line, here = raw.strip(), page["groups"][-1] if page["groups"] else page
        try:
            if line.startswith("## "):
                page["groups"].append({"slug": slug(line[3:]), "title": line[3:], "note": "", "tools": []})
            elif line.startswith("# "):
                page["title"] = line[2:]
            elif line.startswith("> "):
                page["caution"] = line[2:]
            elif line.startswith("See also: "):
                page["see"] = [{"title": m[2], "href": m[3]} for m in LINK.finditer(line)]
            elif line.startswith("|") and not line.startswith(("|---", "| Tool |", "| Resource |")):
                here["tools"].append(_tool([c.strip() for c in line[1:-1].split("|")]))
            elif line and not line.startswith("|"):
                here["note"] = f"{here['note']} {line}".strip()
        except (ValueError, KeyError) as exc:
            raise ValueError(f"{where} line {number}: {exc}") from exc
    for group in page["groups"]:
        group["tools"].sort(key=lambda t: t["rank"])
    return page


def _index(folder: Path) -> tuple[str, str, list[str]]:
    """Title, first paragraph and linked files of a folder's README, in order."""
    text = (folder / "README.md").read_text(encoding="utf-8")
    title, note = re.match(r"# (.+)\n\n((?:.+\n)+)", text).groups()
    return title, " ".join(note.split()), re.findall(r"^- \[[^\]]+\]\(([^)]+)\)", text, re.M)


def _pages(folder: Path) -> list[dict]:
    return [{"slug": name.removesuffix(".md"), **parse((folder / name).read_text(encoding="utf-8"), f"{folder.name}/{name}")}
            for name in _index(folder)[2]]


@lru_cache
def load() -> dict:
    areas = []
    for name in _index(ROOT / "toolbox")[2]:
        folder = (ROOT / "toolbox" / name).parent
        title, note, _ = _index(folder)
        areas.append({"slug": folder.name, "title": title, "note": note, "categories": _pages(folder)})
    return {"areas": areas, "education": _pages(ROOT / "education")}


@lru_cache
def menu() -> dict:
    """What the browser gets: everything except the ranking and the hidden search words."""
    def strip(node):
        if isinstance(node, dict):
            return {k: strip(v) for k, v in node.items() if k not in ("rank", "words")}
        return [strip(n) for n in node] if isinstance(node, list) else node
    return strip(load())
