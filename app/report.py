"""Case report as Markdown. States coverage gaps and conflicts as plainly as findings."""
import re

from . import engine
from .db import now
from .targets import TYPES

MEANING = {
    "CORROBORATED": "Two or more independent origins agree.",
    "AUTHORITATIVE": "One origin, and it is the official record for this fact.",
    "CONFLICT": "Sources give different answers. Resolve before relying on it.",
    "LEAD": "Not independently confirmed. Verify before relying on it.",
}


def md(value) -> str:
    """Values come from outside, so stop them from breaking the table or injecting markup or links."""
    text = " ".join(str(value if value is not None else "").split())
    return re.sub(r"([\\`*_\[\]<>|#!])", r"\\\1", text)


def build(store, case: dict) -> str:
    lookups = [engine.result(store, r["id"]) for r in store.all("SELECT id FROM lookups WHERE case_id=? ORDER BY id", case["id"])]
    chain = store.verify_log()
    out = [f"# Case report: {md(case['name'])}", "", f"Generated {now()} by OSINT Workbench.", "",
           f"- **Purpose:** {md(case['purpose'])}", f"- **Authorization:** {md(case['basis'])}",
           f"- **Scope:** {md(', '.join(filter(None, map(str.strip, case['scope'].splitlines()))) or 'no limits recorded')}", f"- **Opened:** {case['created_at']}",
           f"- **Activity log:** {'intact' if chain['ok'] else 'BROKEN at entry ' + str(chain['broken_at'])} ({chain['entries']} entries)",
           "", "## How to read this", ""]
    out += [f"- **{k}:** {v}" for k, v in MEANING.items()]
    out += ["", "Ratings pair source reliability (A best, E worst) with how well the claim is confirmed (1 best, 5 worst).",
            "Agreement is counted by where data originates, not by how many tools repeat it."]
    for n, r in enumerate(lookups, 1):
        out += ["", f"## {n}. {TYPES[r['type']]}: {md(r['target'])}", "", f"Started {r['started_at']}, {r['state']}."]
        if not r["in_scope"]:
            out += ["", f"**Outside the recorded scope.** Reason given: {md(r['justification'])}"]
        ids = {e["id"]: e for e in r["evidence"]}
        for status in MEANING:
            rows = [c for c in r["claims"] if c["status"] == status]
            if not rows:
                continue
            out += ["", f"### {status.capitalize()} ({len(rows)})", "", "| Claim | Value | Rating | Origins | Sources | Evidence |",
                    "|---|---|---|---|---|---|"]
            for c in rows:
                refs = sorted({s["evidence_id"] for s in c["support"] if s["evidence_id"] in ids})
                out.append(f"| {md(c['claim'])} | {md(c['value'])} | {c['rating']} | {md('; '.join(c['origins']) or 'not established')} | "
                           f"{md('; '.join(c['sources']))} | {', '.join(f'E{i}' for i in refs)} |")
            notes = sorted({f"{c['claim']}: {t}" for c in rows for t in c["notes"]})
            if notes:
                out += ["", "Caveats:", ""] + [f"- {md(t)}" for t in notes]
        out += ["", "### Coverage", "", "| Source | Result | Detail |", "|---|---|---|"]
        out += [f"| {md(x['source'])} | {x['status']} | {md(x['message'])} |" for x in r["runs"]]
        out += ["", "### Evidence", "", "| ID | Source | Retrieved | SHA-256 | Address |", "|---|---|---|---|---|"]
        out += [f"| E{e['id']} | {md(e['source'])} | {e['fetched_at']} | {e['sha256']} | {md(e['url'])} |" for e in r["evidence"]]
    notes = store.all("SELECT * FROM notes WHERE case_id=? ORDER BY id", case["id"])
    if notes:
        out += ["", "## Analyst notes", ""] + [f"- {n['created_at']}: {md(n['body'])}" for n in notes]
    return "\n".join(out) + "\n"
