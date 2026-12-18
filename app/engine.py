"""Runs every source that covers a target, at the same time, and records what each one did."""
import asyncio
import json
import logging
import time

from . import config
from .corroborate import build_claims
from .db import now
from .net import SourceError
from .sources import REGISTRY, Context, NotApplicable

log = logging.getLogger("osint")
SOURCE_LIMIT = 75  # seconds before one slow source is given up on
_tasks: set = set()


def sources_for(kind):
    return [s for s in REGISTRY if kind in s.types]


async def _run_source(client, store, lookup_id, src, kind, target):
    started = time.monotonic()

    def finish(status, message=""):
        store.run("INSERT INTO runs(lookup_id,source,status,message,seconds) VALUES(?,?,?,?,?)", lookup_id, src.name,
                  status, config.redact(message)[:300], round(time.monotonic() - started, 2))

    if src.key and not config.key(src.key):
        return finish("skipped", f"needs {src.key}")
    ctx = Context(client, store, lookup_id, src, kind)
    status, message = None, ""
    try:
        await asyncio.wait_for(src.fn(ctx, target), SOURCE_LIMIT)
    except NotApplicable as exc:
        status, message = "skipped", str(exc)
    except SourceError as exc:
        status, message = "failed", str(exc)
    except TimeoutError:
        status, message = "failed", f"gave up after {SOURCE_LIMIT} seconds"
    except Exception as exc:  # one broken parser must not take down the lookup, but it must be visible
        log.error("source %s failed: %s", src.name, type(exc).__name__)
        status, message = "failed", f"could not read the response ({type(exc).__name__})"
    for o in ctx.obs:
        store.run("INSERT INTO observations(lookup_id,source,data) VALUES(?,?,?)", lookup_id, src.name, json.dumps(o))
    if status == "failed" and ctx.obs:
        status = "partial"
    finish(status or ("found" if ctx.obs else "nothing found"), message or ctx.message)


async def _run_lookup(client, store, lookup_id, kind, target):
    try:
        await asyncio.gather(*(_run_source(client, store, lookup_id, s, kind, target) for s in sources_for(kind)))
        store.run("UPDATE lookups SET state='done', finished_at=? WHERE id=?", now(), lookup_id)
    except Exception as exc:
        log.error("lookup %s failed: %s", lookup_id, type(exc).__name__)
        # The case may have been deleted while this was running; the update is then a no-op.
        store.run("UPDATE lookups SET state='failed', finished_at=? WHERE id=?", now(), lookup_id)


def start(client, store, case_id, kind, target, in_scope, justification) -> int:
    lookup_id = store.run(
        "INSERT INTO lookups(case_id,type,target,justification,in_scope,started_at,state) VALUES(?,?,?,?,?,?,'running')",
        case_id, kind, target, justification, int(in_scope), now())
    task = asyncio.create_task(_run_lookup(client, store, lookup_id, kind, target))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    return lookup_id


def result(store, lookup_id) -> dict | None:
    lookup = store.one("SELECT * FROM lookups WHERE id=?", lookup_id)
    if not lookup:
        return None
    obs = [json.loads(r["data"]) for r in store.all("SELECT data FROM observations WHERE lookup_id=? ORDER BY id", lookup_id)]
    runs = store.all("SELECT source,status,message,seconds FROM runs WHERE lookup_id=? ORDER BY source", lookup_id)
    done = {r["source"] for r in runs}
    if lookup["state"] == "running":
        runs += [{"source": s.name, "status": "running", "message": "", "seconds": None}
                 for s in sources_for(lookup["type"]) if s.name not in done]
    return {**lookup, "runs": runs, "claims": build_claims(obs),
            "evidence": store.all("SELECT * FROM evidence WHERE lookup_id=? ORDER BY id", lookup_id),
            "points": [{k: o[k] for k in ("claim", "value", "source", "lat", "lon")} for o in obs if o.get("lat") is not None]}
