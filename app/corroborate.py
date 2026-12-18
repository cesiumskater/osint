"""Turn raw observations into rated claims.

The rule that matters: agreement is counted by ORIGIN, not by tool. crt.sh and Cert Spotter
both read the Certificate Transparency logs, so together they are one origin. A source whose
upstream is not known (origin None) is listed as support but never counts as independent.

  CORROBORATED   two or more independent origins give the same value
  AUTHORITATIVE  one origin, and it is the system of record for this fact
  LEAD           one origin (or none that can be shown to be independent): verify before relying on it
  CONFLICT       a fact that can have only one value was reported with different values
"""
from collections import defaultdict

ORDER = {"CONFLICT": 0, "CORROBORATED": 1, "AUTHORITATIVE": 2, "LEAD": 3}
ACCURACY = {"CORROBORATED": 1, "AUTHORITATIVE": 2, "LEAD": 3, "CONFLICT": 4}


def _norm(value) -> str:
    return " ".join(str(value).casefold().split()).rstrip(".")


def build_claims(observations: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for o in observations:
        o = {**o, "_n": _norm(o.get("norm") or o["value"])}
        groups[(o["claim"], None if o.get("single") else o["_n"])].append(o)

    claims = []
    for (claim, _), obs in groups.items():
        by_value = defaultdict(list)
        for o in obs:
            by_value[o["_n"]].append(o)
        conflict = len(by_value) > 1
        for same in by_value.values():
            origins = sorted({o["origin"] for o in same if o.get("origin")})
            if conflict:
                status = "CONFLICT"
            elif len(origins) >= 2:
                status = "CORROBORATED"
            elif any(o.get("authoritative") for o in same):
                status = "AUTHORITATIVE"
            else:
                status = "LEAD"
            best = min(o.get("reliability", "D") for o in same)
            accuracy = ACCURACY[status]
            if status == "LEAD" and best >= "D":
                accuracy = 4
            claims.append({
                "claim": claim, "value": same[0]["value"], "status": status,
                "rating": f"{best}{accuracy}", "origins": origins,
                "sources": sorted({o["source"] for o in same}),
                "notes": list(dict.fromkeys(o["note"] for o in same if o.get("note"))),
                "pivot": next((o["pivot"] for o in same if o.get("pivot")), None),
                "support": [{k: o.get(k) for k in ("source", "origin", "reliability", "link", "evidence_id", "note")}
                            for o in same],
            })
    claims.sort(key=lambda c: (c["claim"] == "Candidate entity", c["claim"], ORDER[c["status"]], -len(c["origins"]), str(c["value"])))
    return claims
