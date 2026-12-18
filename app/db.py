"""SQLite storage, the evidence store and the hash-chained activity log."""
import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS cases(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, purpose TEXT NOT NULL, basis TEXT NOT NULL,
  scope TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lookups(
  id INTEGER PRIMARY KEY, case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  type TEXT NOT NULL, target TEXT NOT NULL, justification TEXT, in_scope INTEGER NOT NULL,
  started_at TEXT NOT NULL, finished_at TEXT, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs(
  id INTEGER PRIMARY KEY, lookup_id INTEGER NOT NULL REFERENCES lookups(id) ON DELETE CASCADE,
  source TEXT NOT NULL, status TEXT NOT NULL, message TEXT, seconds REAL);
CREATE TABLE IF NOT EXISTS evidence(
  id INTEGER PRIMARY KEY, lookup_id INTEGER NOT NULL REFERENCES lookups(id) ON DELETE CASCADE,
  source TEXT NOT NULL, url TEXT NOT NULL, http_status INTEGER, sha256 TEXT NOT NULL,
  bytes INTEGER NOT NULL, fetched_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS observations(
  id INTEGER PRIMARY KEY, lookup_id INTEGER NOT NULL REFERENCES lookups(id) ON DELETE CASCADE,
  source TEXT NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS notes(
  id INTEGER PRIMARY KEY, case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  body TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS log(
  id INTEGER PRIMARY KEY, at TEXT NOT NULL, case_id INTEGER, action TEXT NOT NULL,
  detail TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_obs ON observations(lookup_id);
CREATE INDEX IF NOT EXISTS ix_ev ON evidence(lookup_id);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, data_dir=None):
        self.dir = data_dir or config.DATA_DIR
        self.evidence_dir = self.dir / "evidence"
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.con = sqlite3.connect(self.dir / "workbench.db", check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys=ON")
        self.con.execute("PRAGMA journal_mode=WAL")
        self.con.executescript(SCHEMA)
        # A restart kills in-flight work; say so instead of showing it as running forever.
        self.run("UPDATE lookups SET state='interrupted', finished_at=? WHERE state='running'", now())

    def run(self, sql, *args) -> int:
        with self.lock, self.con:
            return self.con.execute(sql, args).lastrowid

    def all(self, sql, *args) -> list[dict]:
        with self.lock:
            return [dict(r) for r in self.con.execute(sql, args)]

    def one(self, sql, *args) -> dict | None:
        rows = self.all(sql, *args)
        return rows[0] if rows else None

    # --- evidence -------------------------------------------------------
    def save_evidence(self, lookup_id, source, url, status, body: bytes, fetched_at) -> int:
        digest = hashlib.sha256(body).hexdigest()
        path = self.evidence_dir / digest
        if not path.exists():
            tmp = self.evidence_dir / f"{digest}.{threading.get_ident()}.tmp"
            tmp.write_bytes(body)
            tmp.replace(path)
        return self.run(
            "INSERT INTO evidence(lookup_id,source,url,http_status,sha256,bytes,fetched_at) VALUES(?,?,?,?,?,?,?)",
            lookup_id, source, config.redact(url), status, digest, len(body), fetched_at)

    def read_evidence(self, sha256: str) -> tuple[bytes, bool]:
        """Return the stored bytes and whether they still match their hash."""
        body = (self.evidence_dir / sha256).read_bytes()
        return body, hashlib.sha256(body).hexdigest() == sha256

    def delete_case(self, case_id: int) -> None:
        with self.lock:
            shas = {r["sha256"] for r in self.all(
                "SELECT sha256 FROM evidence WHERE lookup_id IN (SELECT id FROM lookups WHERE case_id=?)", case_id)}
            self.run("DELETE FROM cases WHERE id=?", case_id)
            for sha in shas:
                if not self.one("SELECT 1 AS x FROM evidence WHERE sha256=?", sha):
                    (self.evidence_dir / sha).unlink(missing_ok=True)

    # --- activity log ---------------------------------------------------
    @staticmethod
    def _digest(prev, at, case_id, action, detail) -> str:
        return hashlib.sha256(json.dumps([prev, at, case_id, action, detail]).encode()).hexdigest()

    def log(self, action: str, detail: str, case_id: int | None = None) -> None:
        with self.lock:
            last = self.one("SELECT hash FROM log ORDER BY id DESC LIMIT 1")
            prev, at = (last["hash"] if last else ""), now()
            self.run("INSERT INTO log(at,case_id,action,detail,prev,hash) VALUES(?,?,?,?,?,?)",
                     at, case_id, action, detail, prev, self._digest(prev, at, case_id, action, detail))

    def verify_log(self) -> dict:
        prev, count = "", 0
        for row in self.all("SELECT * FROM log ORDER BY id"):
            if row["prev"] != prev or row["hash"] != self._digest(
                    prev, row["at"], row["case_id"], row["action"], row["detail"]):
                return {"ok": False, "entries": count, "broken_at": row["id"]}
            prev, count = row["hash"], count + 1
        return {"ok": True, "entries": count, "broken_at": None}
