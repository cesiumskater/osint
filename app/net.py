"""Outbound HTTP. HTTPS only, public addresses only, checked again on every redirect."""
import asyncio
import ipaddress
import socket
import time

import httpx

from . import config
from .db import now

MAX_BYTES = 25_000_000


class SourceError(Exception):
    """A source could not answer. This is a gap in coverage, not a negative result."""


async def _refuse_paid(request: httpx.Request) -> None:
    if config.is_paid(request.url.host):
        raise SourceError(f"refused {request.url.host}: this app never uses paid services")


async def _guard(request: httpx.Request) -> None:
    if request.url.scheme != "https":
        raise SourceError("refused a non-HTTPS address")
    host = request.url.host
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise SourceError(f"could not resolve {host}") from exc
    if any(not ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in infos):
        raise SourceError(f"refused {host}: it resolves to a non-public address")


def make_client(transport=None) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        transport=transport, follow_redirects=True, max_redirects=5,
        timeout=httpx.Timeout(20, connect=8), headers={"User-Agent": config.USER_AGENT},
        limits=httpx.Limits(max_connections=40),
        event_hooks={"request": [_refuse_paid] if transport else [_refuse_paid, _guard]})


RETRY_DELAY = 3


async def fetch(client, method, url, timeout=None, **kw) -> tuple[int, bytes, str]:
    """Return (status, body, final url). A gateway error (502-504) is usually brief, so it gets one retry."""
    got = await _fetch(client, method, url, timeout, **kw)
    if got[0] in (502, 503, 504):
        await asyncio.sleep(RETRY_DELAY)
        got = await _fetch(client, method, url, timeout, **kw)
    return got


async def _fetch(client, method, url, timeout, **kw):
    if timeout:
        kw["timeout"] = timeout
    try:
        async with client.stream(method, url, **kw) as res:
            chunks, size = [], 0
            async for chunk in res.aiter_bytes():
                size += len(chunk)
                if size > MAX_BYTES:
                    raise SourceError("response too large")
                chunks.append(chunk)
            return res.status_code, b"".join(chunks), str(res.url)
    except httpx.TimeoutException as exc:
        raise SourceError("timed out") from exc
    except httpx.HTTPError as exc:
        raise SourceError(f"connection failed ({type(exc).__name__})") from exc


class FeedCache:
    """Keeps whole-list feeds (KEV, OFAC, Tor...) for a few hours so lookups don't re-download them."""

    def __init__(self):
        self.items, self.locks = {}, {}

    async def get(self, client, url, ttl=6 * 3600, timeout=45) -> tuple[bytes, str]:
        async with self.locks.setdefault(url, asyncio.Lock()):
            hit = self.items.get(url)
            if hit and time.monotonic() - hit[0] < ttl:
                return hit[1], hit[2]
            status, body, _ = await fetch(client, "GET", url, timeout=timeout)
            if status != 200:
                raise SourceError(f"HTTP {status}")
            self.items[url] = (time.monotonic(), body, now())
            return self.items[url][1], self.items[url][2]


feeds = FeedCache()
