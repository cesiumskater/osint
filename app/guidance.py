"""Suggests what to do next with a finished lookup, and where to slow down. Plain rules, no AI."""
from collections import Counter

# claim -> (most suggestions to make, why it helps, caution)
PIVOTS = {
    "Resolves to": (2, "See who hosts it and what else is known about that server.", "Shared hosting puts unrelated sites on one address."),
    "Announced by AS": (1, "See which organization runs the network.", "The network owner is usually a provider, not your subject."),
    "Hostname": (1, "The name can reveal the owner or purpose of the server.", "Old names often outlive the service behind them."),
    "Registered domain": (1, "The registration record belongs to the main domain.", ""),
    "Official website": (1, "Check the website's age and setup against the organization's story.", "Confirm the site really belongs to it."),
    "Domain accepts mail": (1, "The domain shows who runs the mailbox.", "For Gmail and similar, the domain says nothing about the person."),
    "Possible vulnerability": (2, "Check whether it is really being exploited.", "Guessed from a version number. Never test it without written permission."),
    "Linked account": (3, "The account holder linked these accounts, which is stronger than a matching name.",
                       "Look only at what your question needs."),
    "Registered owner": (1, "Look the owner up in company registers.", "It is often a trust or leasing company."),
    "Candidate entity": (2, "One of these may be the entity you mean.", "Compare address and registration number before choosing."),
}

# What to think about for each type of target: fine to do, pause first, never do.
BOUNDARIES = {
    "domain": ("Reading public registration, DNS and certificate records.", "Logging in, filling in forms, or opening pages the owner plainly meant to keep private.",
               "Scanning, guessing passwords or testing for weaknesses without written permission."),
    "ip": ("Reading what others have already published about the address.", "Tying an address to a person. Many people can share one.",
           "Connecting to open services you find, even if they have no password."),
    "asn": ("Reading public routing and registry records.", "Assuming the network's owner is responsible for what its customers do.",
            "Scanning the network's address ranges."),
    "email": ("Checking whether the domain is real and which breaches are public.", "Looking up a private person. Is it needed for your question?",
              "Trying passwords, using password resets to reveal accounts, or downloading leaked data."),
    "username": ("Reading public profiles without logging in.", "Combining accounts into a profile of a private person. Stop when the question is answered.",
                 "Contacting the person under a false identity, or posting what you found."),
    "company": ("Reading registers, filings and sanctions lists.", "Researching employees. Keep to their work role.",
                "Publishing a sanctions or fraud claim from a name match alone."),
    "cve": ("Reading advisories and planning patches.", "Reading exploit code. Do it only in an isolated lab.", "Running an exploit on systems you do not own or have permission to test."),
    "hash": ("Looking up the hash.", "Uploading the file itself. It may hold private data and become public.", "Opening a suspicious file on your everyday computer."),
    "aircraft": ("Reading the public register and flight data.", "Following a private person's movements over time.", "Publishing where someone is right now."),
    "crypto": ("Reading the public blockchain.", "Naming the person behind an address. Labels are often guesses.", "Sending funds, or contacting a suspect."),
    "phone": ("Checking the number's country and line type.", "Searching for who uses it. Is it needed for your question?",
              "Calling under a false identity, or reaching someone's voicemail or account."),
    "vin": ("Decoding the vehicle and checking recalls.", "Linking the vehicle to a person.", "Getting owner details from motor vehicle records without a purpose the law allows."),
    "mac": ("Finding the maker of a device.", "Looking up where a device has been seen.", "Tracking a person through their device."),
    "place": ("Comparing maps, satellite images and weather.", "Locating a private home, or a photo posted by a minor.", "Publishing a live location that could put someone in danger."),
}


def suggest(lookup: dict) -> dict:
    claims, steps, seen = lookup["claims"], [], {(lookup["type"], lookup["target"].casefold())}
    conflicts = sorted({c["claim"] for c in claims if c["status"] == "CONFLICT"})
    for name in conflicts[:3]:
        steps.append({"kind": "check", "title": f"Settle the conflict over \"{name}\"",
                      "why": "Open each value and compare dates and methods. Prefer the official record, and write down why you chose it."})
    failed = [r["source"] for r in lookup["runs"] if r["status"] in ("failed", "partial")]
    if failed:
        steps.append({"kind": "check", "title": f"Try again later: {', '.join(failed[:4])}",
                      "why": "These did not fully answer, so the picture has a gap."})
    used = Counter()
    for c in sorted(claims, key=lambda c: (c["status"] == "LEAD", -len(c["origins"]))):
        limit, why, caution = PIVOTS.get(c["claim"], (0, "", ""))
        pivot = c["pivot"]
        if not pivot or used[c["claim"]] >= limit or (pivot["type"], pivot["value"].casefold()) in seen:
            continue
        seen.add((pivot["type"], pivot["value"].casefold()))
        used[c["claim"]] += 1
        steps.append({"kind": "pivot", "title": f"{c['claim']}: {pivot['value']}", "pivot": pivot, "why": why, "caution": caution})
    leads = sum(c["status"] == "LEAD" for c in claims)
    if leads:
        steps.append({"kind": "check", "title": f"Confirm the leads you plan to use ({leads} found)",
                      "why": "Find a second source that did not get its data from the first. Ignore the leads your question does not need."})
    fine, pause, never = BOUNDARIES[lookup["type"]]
    return {"steps": steps[:10], "boundary": {"fine": fine, "pause": pause, "never": never}}
