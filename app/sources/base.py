"""Source registry and the context each source uses to fetch evidence and record observations."""
import json
from dataclasses import dataclass, field

from .. import config, net
from ..db import now
from ..net import SourceError


class NotApplicable(Exception):
    """This source does not cover this particular target (for example IPv6)."""


@dataclass
class Source:
    name: str
    types: tuple
    reliability: str          # A-E, the source-reliability half of the Admiralty rating
    sends: str                # what leaves your machine, shown on the Sources page
    fn: object
    key: str | None = None


REGISTRY: list[Source] = []


def source(name, types, reliability, sends="the target", key=None):
    def wrap(fn):
        REGISTRY.append(Source(name, tuple(types.split()), reliability, sends, fn, key))
        return fn
    return wrap


@dataclass
class Context:
    client: object
    store: object
    lookup_id: int
    source: Source
    kind: str
    obs: list = field(default_factory=list)
    last_evidence: int | None = None
    message: str = ""

    async def get(self, url, *, method="GET", missing=(404,), timeout=None, **kw):
        """Fetch, store the raw body as evidence, and return parsed JSON (or text).
        Returns None when the source clearly says it has no record."""
        status, body, final = await net.fetch(self.client, method, url, timeout=timeout, **kw)
        self.last_evidence = self.store.save_evidence(self.lookup_id, self.source.name, final, status, body, now())
        if status in missing:
            return None
        if status == 429:
            raise SourceError("rate limited; try again later")
        if status in (401, 403):
            raise SourceError(f"access refused (HTTP {status})")
        if status >= 400:
            raise SourceError(f"HTTP {status}")
        return _parse(body)

    async def feed(self, url, ttl=6 * 3600):
        body, fetched = await net.feeds.get(self.client, url, ttl)
        self.last_evidence = self.store.save_evidence(self.lookup_id, self.source.name, url, 200, body, fetched)
        return body

    def add(self, claim, value, origin, *, single=False, authoritative=False, note="", link="", pivot=None,
            norm=None, lat=None, lon=None):
        if value in (None, "", []):
            return
        if claim == "Linked account" and str(value).startswith("github: "):
            pivot = {"type": "username", "value": str(value).removeprefix("github: ")}
        self.obs.append({
            "claim": claim, "value": str(value)[:600], "origin": origin, "single": single,
            "authoritative": authoritative, "note": note, "link": link, "pivot": pivot, "norm": norm,
            "lat": lat, "lon": lon, "source": self.source.name, "reliability": self.source.reliability,
            "evidence_id": self.last_evidence})


def _parse(body: bytes):
    text = body.decode("utf-8", "replace")
    try:
        return json.loads(text)
    except ValueError:
        return text


def key(name):
    return config.key(name)


def expect(data, kind):
    """Some services answer 200 with an HTML error page. Treat that as a failure, not as 'no results'."""
    if not isinstance(data, kind):
        raise SourceError("unexpected response format")
    return data
