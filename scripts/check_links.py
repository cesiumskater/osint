"""Opens every link in the toolbox and education folders once, and lists the ones that need a look. Needs internet.

    python scripts/check_links.py

Some sites answer only real browsers. Those are listed apart: open them yourself before you call them dead.
"""
import asyncio
import sys
from pathlib import Path
from urllib.parse import urlsplit

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent))
from app import toolbox  # noqa: E402

AGENT = "osint-workbench-link-check/1.0 (+https://github.com/cesiumskater/osint)"
REFUSED = (401, 403, 405, 406, 429, 464, 503)  # 464: the site wants HTTP/2, which every browser speaks and this script does not


def links():
    box = toolbox.load()
    for page in [c for a in box["areas"] for c in a["categories"]] + box["education"]:
        for group in page["groups"]:
            for t in group["tools"]:
                yield t["name"], t["url"], f"{page['title']}, {group['title']}"


def owner(url) -> str:
    return ".".join((urlsplit(str(url)).hostname or "").split(".")[-2:])  # sites often move pages between their own hosts


async def check(client, limit, name, url, where) -> tuple[str, str]:
    async with limit:
        try:
            async with client.stream("GET", url) as r:  # the headers are enough
                status, landed = r.status_code, r.url
        except httpx.HTTPError as exc:
            return "No answer, try again later", f"{name} ({where}): {url} {type(exc).__name__}"
    if status in REFUSED:
        return "Refuses scripts, check in a browser", f"{name} ({where}): {url} {status}"
    if status >= 500:
        return "No answer, try again later", f"{name} ({where}): {url} {status}"
    if status >= 400:
        return "Broken", f"{name} ({where}): {url} {status}"
    if owner(landed) != owner(url):
        return "Moved", f"{name} ({where}): {url} now goes to {landed}"
    return "Fine", name


async def main() -> int:
    limit = asyncio.Semaphore(8)
    async with httpx.AsyncClient(headers={"User-Agent": AGENT}, follow_redirects=True, timeout=30) as client:
        results = await asyncio.gather(*(check(client, limit, *link) for link in links()))
    for verdict in ("Broken", "No answer, try again later", "Moved", "Refuses scripts, check in a browser"):
        found = sorted(text for v, text in results if v == verdict)
        if found:
            print(f"\n{verdict} ({len(found)})", *found, sep="\n  ")
    print(f"\n{sum(v == 'Fine' for v, _ in results)} of {len(results)} links are fine.")
    return int(any(v == "Broken" for v, _ in results))


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
