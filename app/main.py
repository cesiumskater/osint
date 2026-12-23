"""Web API. Single user, meant to be reached from this computer only."""
import json
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import __version__, config, engine, feeds, finder, guidance, net, report, targets, toolbox, triage
from .db import Store, now
from .sources import REGISTRY

STATIC = Path(__file__).parent / "static"
CSP = ("default-src 'self'; img-src 'self' data: https://tile.openstreetmap.org; object-src 'none'; "
       "base-uri 'none'; frame-ancestors 'none'; form-action 'self'")


@asynccontextmanager
async def lifespan(app):
    app.state.store = Store()
    app.state.client = net.make_client()
    yield
    await app.state.client.aclose()


app = FastAPI(title="OSINT Workbench", version=__version__, lifespan=lifespan, docs_url=None, redoc_url=None)


@app.middleware("http")
async def protect(request: Request, call_next):
    # A web page you visit must not be able to drive this app from your browser.
    origin = request.headers.get("origin")
    if request.method not in ("GET", "HEAD") and origin and urlsplit(origin).netloc != request.headers.get("host"):
        return JSONResponse({"detail": "Cross-site request refused."}, 403)
    if request.headers.get("sec-fetch-site") == "cross-site" and request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Cross-site request refused."}, 403)
    res = await call_next(request)
    res.headers.update({"Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff",
                        "Referrer-Policy": "strict-origin-when-cross-origin", "Cache-Control": "no-cache"})
    return res


# Added last so it runs first: refuses unexpected Host headers (DNS rebinding).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=config.ALLOWED_HOSTS)


class NewCase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    purpose: str = Field(min_length=10, max_length=1000)
    basis: str = Field(min_length=3, max_length=500)
    scope: str = Field(default="", max_length=5000)
    confirmed: bool


class NewLookup(BaseModel):
    target: str = Field(min_length=1, max_length=255)
    type: str = "auto"
    justification: str = Field(default="", max_length=500)


class Text(BaseModel):
    text: str = Field(min_length=1, max_length=50_000)


class Question(BaseModel):
    text: str = Field(max_length=300)
    type: str = ""  # set when the text is one value of a known type


def store() -> Store:
    return app.state.store


def get_case(case_id: int) -> dict:
    case = store().one("SELECT * FROM cases WHERE id=?", case_id)
    if not case:
        raise HTTPException(404, "That case does not exist.")
    return case


@app.get("/api/health")
def health():
    return {"ok": True, "version": __version__}


@app.get("/api/cases")
def cases():
    return store().all("SELECT c.*, (SELECT count(*) FROM lookups l WHERE l.case_id=c.id) AS lookups FROM cases c ORDER BY id DESC")


@app.post("/api/cases", status_code=201)
def create_case(body: NewCase):
    if not body.confirmed:
        raise HTTPException(422, "Confirm that you are authorized to do this research.")
    values = [v.strip() for v in (body.name, body.purpose, body.basis, body.scope)]
    if not values[0] or len(values[1]) < 10 or len(values[2]) < 3:
        raise HTTPException(422, "Fill in the name, purpose and authorization.")
    # SQLite would give a new case the number of the last deleted one, and the activity log would show both under it.
    case_id = store().run("INSERT INTO cases(id,name,purpose,basis,scope,created_at) SELECT max(n)+1,?,?,?,?,? FROM "
                          "(SELECT 0 AS n UNION SELECT id FROM cases UNION SELECT case_id FROM log)", *values, now())
    store().log("case opened", f"purpose: {values[1]} | authorization: {values[2]}", case_id)
    return get_case(case_id)


@app.get("/api/cases/{case_id}")
def case_detail(case_id: int):
    return {**get_case(case_id),
            "lookups": store().all("SELECT * FROM lookups WHERE case_id=? ORDER BY id DESC", case_id),
            "notes": store().all("SELECT * FROM notes WHERE case_id=? ORDER BY id DESC", case_id)}


@app.delete("/api/cases/{case_id}")
def delete_case(case_id: int):
    get_case(case_id)
    if store().one("SELECT 1 AS x FROM lookups WHERE case_id=? AND state='running'", case_id):
        raise HTTPException(409, "A lookup is still running. Wait for it to finish, then delete the case.")
    store().delete_case(case_id)
    store().log("case deleted", "results and evidence removed", case_id)
    return {"ok": True}


@app.post("/api/cases/{case_id}/notes", status_code=201)
def add_note(case_id: int, body: Text):
    get_case(case_id)
    store().run("INSERT INTO notes(case_id,body,created_at) VALUES(?,?,?)", case_id, body.text.strip()[:5000], now())
    store().log("note added", "", case_id)
    return {"ok": True}


@app.post("/api/cases/{case_id}/lookups", status_code=202)
async def create_lookup(case_id: int, body: NewLookup):
    case = get_case(case_id)
    kind = targets.detect(body.target) if body.type == "auto" else body.type
    try:
        target = targets.normalise(kind, body.target)
    except targets.BadTarget as exc:
        raise HTTPException(422, str(exc)) from exc
    inside, reason = targets.in_scope(case["scope"], kind, target), body.justification.strip()
    if not inside and len(reason) < 10:
        raise HTTPException(409, f"{target} is outside this case's scope. Say why this lookup is justified (10 characters or more).")
    lookup_id = engine.start(app.state.client, store(), case_id, kind, target, inside, reason)
    store().log("lookup", f"{kind}: {target}" + ("" if inside else f" | OUTSIDE SCOPE, reason: {reason}"), case_id)
    return {"id": lookup_id, "type": kind, "target": target}


@app.get("/api/lookups/{lookup_id}")
def lookup(lookup_id: int):
    res = engine.result(store(), lookup_id)
    if not res:
        raise HTTPException(404, "That lookup does not exist.")
    return {**res, "guidance": None if res["state"] == "running" else guidance.suggest(res)}


@app.get("/api/evidence/{evidence_id}")
def evidence(evidence_id: int):
    row = store().one("SELECT * FROM evidence WHERE id=?", evidence_id)
    if not row:
        raise HTTPException(404, "That evidence does not exist.")
    try:
        body, intact = store().read_evidence(row["sha256"])
    except FileNotFoundError as exc:
        raise HTTPException(410, "The evidence file is missing from disk.") from exc
    # Always a plain-text download: this content came from outside and must never run as a page.
    return Response(body, media_type="text/plain; charset=utf-8", headers={
        "Content-Disposition": f'attachment; filename="E{evidence_id}_{row["sha256"][:12]}.txt"',
        "X-Evidence-Intact": "yes" if intact else "NO"})


@app.get("/api/evidence/{evidence_id}/verify")
def verify_evidence(evidence_id: int):
    row = store().one("SELECT * FROM evidence WHERE id=?", evidence_id)
    if not row:
        raise HTTPException(404, "That evidence does not exist.")
    try:
        return {**row, "intact": store().read_evidence(row["sha256"])[1]}
    except FileNotFoundError:
        return {**row, "intact": False}


@app.get("/api/cases/{case_id}/report.md")
def report_md(case_id: int):
    case = get_case(case_id)
    store().log("report exported", "markdown", case_id)
    return PlainTextResponse(report.build(store(), case), media_type="text/markdown; charset=utf-8",
                             headers={"Content-Disposition": f'attachment; filename="case-{case_id}-report.md"'})


@app.get("/api/cases/{case_id}/export.json")
def export_json(case_id: int):
    case = case_detail(case_id)
    case["lookups"] = [engine.result(store(), r["id"]) for r in reversed(case["lookups"])]
    store().log("report exported", "json", case_id)
    return JSONResponse(case, headers={"Content-Disposition": f'attachment; filename="case-{case_id}.json"'})


@app.get("/api/log")
def activity(case_id: int | None = None):
    where, args = ("WHERE case_id=?", [case_id]) if case_id else ("", [])
    return {"check": store().verify_log(),
            "entries": store().all(f"SELECT id,at,case_id,action,detail FROM log {where} ORDER BY id DESC LIMIT 500", *args)}


@app.get("/api/sources")
def sources():
    return [{"name": s.name, "types": s.types, "reliability": s.reliability, "sends": s.sends, "key": s.key,
             "ready": not s.key or bool(config.key(s.key))} for s in REGISTRY]


@app.get("/api/types")
def types():
    return targets.TYPES


@app.post("/api/triage")
async def run_triage(body: Text):
    cves = triage.extract(body.text)
    if not cves:
        raise HTTPException(422, "No CVE numbers found. They look like CVE-2021-44228.")
    if len(cves) > triage.MAX_CVES:
        raise HTTPException(422, f"Found {len(cves)} CVEs. Triage up to {triage.MAX_CVES} at a time.")
    store().log("triage", ", ".join(cves))
    try:
        return await triage.run(app.state.client, cves)
    except net.SourceError as exc:
        raise HTTPException(502, str(exc)) from exc


async def _layer(coro):
    try:
        items, warnings = await coro
    except net.SourceError as exc:
        raise HTTPException(502, config.redact(str(exc))) from exc
    return {"items": items, "warnings": warnings, "fetched": now()}


@app.get("/api/map/aircraft")
async def map_aircraft(lat: float = Query(ge=-90, le=90), lon: float = Query(ge=-180, le=180), nm: int = Query(100, ge=5, le=250)):
    return await _layer(feeds.aircraft(app.state.client, lat, lon, nm))


@app.get("/api/map/{layer}")
async def map_layer(layer: str):
    if layer not in feeds.LAYERS:
        raise HTTPException(404, "Unknown map layer.")
    return await _layer(feeds.LAYERS[layer](app.state.client))


@app.get("/api/cases/{case_id}/points")
def case_points(case_id: int):
    get_case(case_id)
    rows = store().all("SELECT o.data, l.target FROM observations o JOIN lookups l ON l.id=o.lookup_id WHERE l.case_id=?", case_id)
    points = [(json.loads(r["data"]), r["target"]) for r in rows]
    return [{"lat": o["lat"], "lon": o["lon"], "title": t, "detail": f"{o['claim']}: {o['value']}. {o['note']}",
             "sources": [o["source"]], "status": "LEAD", "time": None, "link": o["link"]}
            for o, t in points if o.get("lat") is not None]


@app.get("/api/toolbox")
def get_toolbox():
    return toolbox.menu()


@app.post("/api/find")
def find_tools(body: Question):  # POST keeps what you type out of the address, and so out of any server log
    if not body.type:
        return finder.find(body.text)
    if body.type not in targets.TYPES:
        raise HTTPException(422, "Unknown type.")
    return {"tools": finder.for_value(body.type, body.text)}


app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
