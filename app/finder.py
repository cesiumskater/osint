"""Finds tools from a name, a description of the job, or a pasted value.

Plain word matching, no AI. What you type is not stored or sent anywhere: the answer comes from the app's own files.
"""
import json
import math
import re
from difflib import get_close_matches
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, urlsplit

from . import toolbox
from .targets import ICAO, TYPES, BadTarget, detect, normalise

# Words that say nothing about the job.
STOP = frozenset("""a about after against all am an analyse analyser analysing analysis analyst analysts analyze analyzer analyzing and any are as
 at be been before being best both but by can cannot check could detect detecting did do does doing done down each else ever
 every find for free from get gets getting give go good got had has have having hello help hey hi his how i if in inside into
 investigate investigating investigation investigations is it its just keep keeps kind know let like list look looking lot lots
 many me missed more most much my need needs new no not now of off on once one online or other our out over own please put
 really recommend research researching run same search see seen show so some somebody someone something stuff such take takes
 taking tell than thanks that the their them then there these they thing things think this those time to too tool tools tried
 try trying up us use used useful using very want wants was way ways we well were what whats when where which while who whom
 whos whose why will with without work working would you your""".split())
# Words that mean the same thing here. A match through this list counts for less than a direct one.
SAME = [frozenset(line.split()) for line in """
 own owner ownership belong holder registrant whois
 register registration registered registry registrar
 website webpage site domain page
 link url
 photo picture image pic photograph screenshot
 video clip footage film youtube
 phone telephone cell mobile number caller
 email mail inbox gmail
 username handle nickname alias account profile
 person people individual human
 company business firm corporation organization organisation employer vendor supplier startup contractor
 charity nonprofit ngo
 plane airplane aircraft jet flight helicopter
 ship vessel boat yacht tanker
 car vehicle truck
 crypto cryptocurrency bitcoin ethereum wallet blockchain btc eth coin
 attacker actor adversary apt group gang threat
 malware virus trojan infected payload malicious antivirus
 safe malicious legit suspicious dangerous reputation bad trust scam
 phishing scam fraud fake spoofed phish
 breach leak exposed hacked compromised stolen dump
 password credential login
 vulnerability vulnerable cve flaw bug weakness
 exploit poc
 darknet dark onion tor
 anonymous privacy opsec hide vpn proxy
 log event evtx siem
 rule detection signature query
 sandbox detonate
 decode deobfuscate decrypt
 geolocate location place map gps coordinates
 satellite aerial imagery
 court lawsuit case docket legal sued
 sanction watchlist screening
 archive old history historical past deleted snapshot previous
 capture save preserve evidence proof screenshot
 c2 beacon beaconing command
 memory ram
 network traffic pcap packet
 endpoint edr computer host laptop workstation
 office365 o365 m365 microsoft365 entra azuread
 ransomware extortion encrypted
 honeypot honeytoken decoy deception trap bait
 monitor watch alert track tracker
 automate automation workflow soar
 weather rain
 property house deed estate land
 employee staff worker
 news press article headline
 map chart graph visualize diagram
 share sharing exchange send
 mac macos osx apple
 store shop seller
""".strip().splitlines()]
ATTACK = r"(malware|ransomware|attack\w*|campaign|virus|intrusion)"
PICTURE = r"(photo|picture|image|video|pic|clip)"
# Everyday phrasing -> words the tools are described with.
PHRASES = [(re.compile(p), words) for p, words in (
    (rf"\bwho\b(?!.*\b{ATTACK}\b).*\b(owns?|runs?|behind|registered|operates|controls)\b", "owner"),
    (rf"\b(who|which (group|gang|hackers?))\b.*\b({ATTACK}|hacked)\b|\bhackers?\b", "threat actor group"),
    (r"\bwho\b.*\b(owns?|runs?|behind|registered|operates|hosts?)\b.*\b(domain|web ?(site|page)|site|url)\b", "whois"),
    (r"\bwho\b.*\bowns?\b.*\b(house|home|property|land|building|apartment)\b", "deed property"),
    (r"\b(someone|somebody|person|people|his|her|their)\b(?!.*\b(ip|e-?mail|mac|web|crypto|bitcoin|wallet)\b).*\baddress"
     r"|\bwhere\b.*\b(someone|somebody|person|he|she|they)\b.*\blives?\b", "person home property"),
    (r"\blook(s|ing)?[ -]?(a)?like\b", "lookalike"),
    (r"\b(link (analysis|chart)|mind ?map)", "graph visualize relationships"),
    (r"\bcti\b", "threat intelligence"),
    (r"\b(catfish|dating|romance)", "reverse image photo"),
    (rf"\b(where|who|first|source|origin(al)?)\b.*\b{PICTURE}\b.*\b(come|came|copied|stolen|from)\b|\b(source|origin(al)?) of .*\b{PICTURE}\b", "reverse image original"),
    (rf"\bwhere\b(?!.*\b(come|came|copied)\b).*\b({PICTURE}|taken|filmed|shot)\b|\blocation of .*\b{PICTURE}\b", "geolocate taken"),
    (r"\b(is|are)\b.*\b(safe|legit|legitimate|scam|malicious|dangerous|bad|trustworthy)\b", "malicious"),
    (r"\bwho\b.*\b(call(ed|s|ing)|text(ed|ing))\b", "caller phone"),
    (r"\blateral(ly)? mov", "lateral movement logon"),
    (r"\bwhat does .*\b(file|program|exe|malware|sample)\b.*\bdo\b", "sandbox"),
    (r"\b(run|open|execute|detonate)\b.*\b(malware|virus|trojan|sample)\b", "sandbox"),
    (r"\bwhat does\b.*\bcommand\b", "explain"),
    (r"\b(what|which) ransomware\b|\bidentify\b.*\bransomware\b", "identify ransomware"),
    (r"\b(used to (say|look)|looked like|old(er)? versions?)\b|\b(site|website|page)\b.*\b((19|20)\d\d|chang(e|es|ed|ing))\b", "old version archive"),
    (r"\b(store|shop|seller|website|site)\b.*\b(fake|real|legit|scam|fraud\w*)\b|\b(fake|scam) (store|shop|website|site)\b", "malicious link domain age"),
    (r"\bdetect(ing)?\b", "detection"),
    (r"\bhide\b.*\b(ip|identity|location|address)\b|\banonymous", "anonymous privacy"),
    (r"\b(zero|0)[ -]?days?\b", "exploited vulnerability"),
    (r"\blog(s|ged|ging)? ?(in|into|on|onto) ?(to)? (this|my|a|the|our) (computer|pc|laptop|server|machine)\b", "logon event"),
    (r"\b(been|got|was|were) hacked\b", "breach"),
)]
# Asking to be taught. ABOUT_LEARNING says nothing about the subject, so it is dropped: "learn osint" looks for "osint".
ABOUT_LEARNING = (r"learn(ing)?|class(es)?|training|train (as|to|for|in)|teach|tutorials?|careers?|(?<!fake )jobs?(?! (scam|offer|ad|post|listing)s?\b)"
                  r"|become|becoming|study|get(ting)? started"
                  r"|start(ing)? (in|out)|where (do|should|can|to) (i )?(start|begin)|break(ing)? into|new to")
# "Certificate" is left out on purpose: here it nearly always means a website's.
LEARN = re.compile(rf"\b({ABOUT_LEARNING}|courses?|certifications?|certified|(best|good|which|what) certs?|exams?|beginners?|newbie|books?|ctfs?"
                   r"|practi[cs]e|exercises?)\b")
TEACH_ME = re.compile(rf"\b({ABOUT_LEARNING})\b")
# "APT28", "FIN7", "Fancy Bear", "Volt Typhoon": how vendors name threat groups, and the tools that know those names.
GROUP = re.compile(r"\b(apt|fin|unc|ta|storm|dev|uac)[ -]?\d+\b"
                   r"|\w+ (bear|panda|kitten|spider|chollima|typhoon|blizzard|sandstorm|sleet|tempest)\b")
GROUPS = ("MITRE ATT&CK Groups", "ETDA Threat Group Cards", "MISP Galaxy", "Microsoft threat actor names", "ORKL", "Malpedia")
# Any other unknown word is usually a name too: of malware, a flaw, a company or a person.
NAMES = ("ORKL", "Malpedia", "MITRE ATT&CK Groups", "NVD", "OpenSanctions", "OpenCorporates")
# The step-by-step guides (the playbooks in static/learn.json), and the questions that call for each.
SITE = r"(web ?sites?|sites?|web ?pages?|domains?|shops?|stores?|sellers?)"
DOUBT = r"(real|fake|legit\w*|genuine|scam\w*|fraud\w*|phish\w*|trust\w*|safe|suspicious|shady|believ\w*)"
GUIDES = {title: re.compile(pattern) for title, pattern in {
    "Check a website": rf"\bwho\b.*\b(owns?|runs?|behind|registered|hosts?|made)\b.*\b{SITE}\b|\b{SITE}\b.*\b{DOUBT}\b|\b{DOUBT}\b.*\b{SITE}\b",
    "Check a suspicious email": rf"^(?!.*\b{SITE}\b).*\b(phish\w*|spoof\w*|eml|e-?mail headers?)\b|\b{DOUBT}\b.*\be-?mails?\b|\be-?mails?\b.*\b{DOUBT}\b|\bwho\b.*\bsent\b.*\be-?mail\b",
    "Research a company": r"\bdue diligence\b|(?=.*(?<!my )(?<!our )\b(compan(y|ies)|business(es)?|firms?|suppliers?|vendors?|contractors?|employers?|charit(y|ies))\b)"
                          rf"(?=.*\b({DOUBT}|exists?|own\w*|behind|sanction\w*|background|research|vet|registered|directors?)\b)",
    "Follow a username": r"\b(user ?names?|nicknames?)\b|\b(social media|online|other|linked)\b.*\b(accounts?|profiles?)\b",
    "Triage a security alert": r"^(?!.*\b(share|sharing|send|government|official|early|automat\w*)\b).*\b(alerts?(?! me\b)|indicators?|iocs?)\b|\b(suspicious|malicious|bad|strange|unknown) (ip|address|hash|login|traffic|connection)"
                               r"|\b(ip|hash)\b.*\b(malicious|bad|dangerous|attack\w*|belongs?)\b",
    "Find where a photo was taken": rf"\bgeolocat|\bwhere\b(?!.*\b(come|came|copied)\b).*\b({PICTURE}|taken|filmed|shot)\b|\b{PICTURE}\b.*\b(taken|filmed|location)\b",
    "Trace a crypto scam payment": r"(?=.*\b(bitcoin|btc|crypto\w*|ethereum|wallets?|coins?)\b)(?=.*\b(scam\w*|stolen|stole|trac\w+|follow|sent|paid|lost|fraud|launder\w*|mixers?)\b)",
    "Check a vehicle before buying": r"\b(cars?|vehicles?|trucks?|vin)\b",
    "Decide which flaw to patch first": r"\bpatch\w*\b|(?=.*\b(vulnerabilit\w+|cves?|flaws?)\b)(?=.*\b(first|priorit\w+|urgent|exploited|matter|triage|sort)\b)",
    "Pivot from one indicator to the rest": r"\bpivot|\binfrastructure\b|\b(related|connected|linked|other|same)\b.*\b(domains?|servers?|sites?)\b|\bwhat else\b.*\b(server|runs?|owns?|hosted)\b",
    "Profile a threat group": rf"\b(threat|ransomware|apt)\b.*\b(groups?|gangs?|actors?)\b|\bhackers?\b|\bwho\b.*\b(group|{ATTACK})\b|{GROUP.pattern}",
    "Run your first threat hunt": r"\bhunt(s|ing|ers?)?\b",
}.items()}
# File names look like domains. Leave them alone.
FILES = frozenset("""bat bin csv dll dmp doc docx eml evtx exe gif hta htm html iso jar jpeg jpg js json lnk log msg msi pcap pcapng pdf php
 png ppt pptx ps1 rar sys txt vbs xls xlsx xml yaml yml zip""".split())
EXACT = frozenset(("ip", "domain", "email", "hash", "cve", "asn", "mac", "crypto", "vin", "phone", "place"))
# One word with a link in it, and the host in that link: [::1] or example.com.
LINK = re.compile(r"\S*?://(?:[^/?#\s@]*@)?(?:\[([0-9a-f:.]+)\]|([^/?#\s:@\[\]()<>\"',;]+))\S*", re.I)
# The values that people write with spaces in them: phone numbers and coordinates.
SPACED = re.compile(r"\+\d[\d\s().-]{6,20}\d|(?<![\w.-])(?:1[\s.-])?\(?[2-9]\d\d\)?[\s.-]\s?\d{3}[\s.-]\d{4}(?![\w-])"
                    r"|-?\d{1,2}\.\d+\s*,\s*-?\d{1,3}\.\d+")
SPELLING = ((r"(behavi|col|neighb|fav|rum)our", r"\1or"), (r"\b(defen|licen)ce", r"\1se"), (r"isation\b", "ization"), (r"yse\b", "yze"))
PRIOR = (1.15, 1.08, 1.0, 0.94)  # free with a lot of data, paid with a lot, free with some, paid with some


def stem(word: str) -> str:
    """Rough on purpose: the same rule is applied to the tools and to what you type."""
    if word == "news":
        return word
    if len(word) > 7 and word.endswith("ship"):
        word = word[:-4]
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 4 and word.endswith(("sses", "shes", "ches", "xes")):
        word = word[:-2]
    elif len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    while end := next((e for e in ("ing", "ed", "er") if word.endswith(e) and len(word) - len(e) >= 3), ""):
        word = word[:-len(end)]
        if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "sl":
            word = word[:-1]
    return word[:-1] if len(word) > 4 and word.endswith("e") else word


def words(text: str) -> list[str]:
    text = text.lower().replace("att&ck", "attck").replace("e-mail", "email").replace("wi-fi", "wifi").replace("'s ", " ")
    for british, american in SPELLING:
        text = re.sub(british, american, text)
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text) if w not in STOP and (len(w) > 1 or w == "x")]


SYNONYMS: dict[str, set] = {}
for _group in SAME:
    _stems = {stem(w) for w in _group}
    for _w in _stems:
        SYNONYMS.setdefault(_w, set()).update(_stems - {_w})


class Index:
    """Scores short texts against a query. Rare words count for more."""

    def __init__(self, items: list[dict]):
        self.items, self.names, self.weights, seen = items, [], [], {}
        for item in items:
            weight: dict[str, float] = {}
            for text, value in item["text"]:
                for w in set(words(text)):  # the best place a word appears, plus a little for each other place
                    before = weight.get(w, 0)
                    weight[w] = max(value, before) + 0.25 * min(value, before)
            self.weights.append(weight)
            self.names.append(re.sub(r"[^a-z0-9]", "", item["name"].lower()))
            for w in weight:
                seen[w] = seen.get(w, 0) + 1
        self.rarity = {w: math.log(1 + len(items) / n) for w, n in seen.items()}
        self.vocabulary = list(self.rarity)

    def _variants(self, term: str, typing: str) -> dict[str, float]:
        """Words of the index that a search word may stand for. `typing` is the unfinished last word, if this is it."""
        found = {w: 0.55 for w in SYNONYMS.get(term, ()) if w in self.rarity}
        start = typing or (term if term not in self.rarity and len(term) > 4 else "")
        if len(start) > 1:
            guess = 0.3 if term in self.rarity else 0.8  # "car" is a word already, but it could still become "carrier"
            found.update({w: guess for w in self.vocabulary if w.startswith(start)})
        if term in self.rarity:
            found[term] = 1.0
        if not found and len(term) > 3:  # half a word ending, or a typing mistake
            found = {w: 0.7 for w in self.vocabulary if 3 * len(w) >= 2 * len(term) and term.startswith(w)} or dict.fromkeys(
                get_close_matches(term, self.vocabulary, 3, 0.82), 0.6)
        return found

    @staticmethod
    def _points(variants: dict[str, dict[str, float]], weight: dict[str, float], rarity: dict[str, float]) -> list[float]:
        """What each search word earns. One word of the item can satisfy only one of them, and direct matches go first."""
        used, points = {t for t in variants if t in weight}, []
        for term, options in variants.items():
            if term in weight:
                points.append(weight[term] * rarity[term])
                continue
            value, word = max(((v * weight[w] * rarity[w], w) for w, v in options.items() if w in weight and w not in used), default=(0, ""))
            used.add(word)
            points.append(value)
        return points

    def search(self, terms: list[str], typing: str = "", raw: str = "") -> list[tuple[float, dict]]:
        variants = {t: v for t in dict.fromkeys(terms) if (v := self._variants(t, typing if t == terms[-1] else ""))}
        name, several = re.sub(r"[^a-z0-9]", "", raw.lower()), len(raw.split()) > 1
        hits = []
        for item, weight, own in zip(self.items, self.weights, self.names, strict=True):
            points = self._points(variants, weight, self.rarity)
            matched = sum(p > 0 for p in points)
            score = sum(points) * (0.35 + 0.65 * (matched / len(variants)) ** 2) * PRIOR[item.get("rank", 2)] if variants else 0
            if len(name) > 1 and (own.startswith(name) or (several and name in own)):  # typing the tool's own name
                score += 1000 if own == name else 200
            if score:
                hits.append((score, item))
        return sorted(hits, key=lambda h: -h[0])


def _relevant(hits: list, share: float, most: int) -> list[dict]:
    """Drops the weak tail. Name matches do not push everything else out."""
    best = max((s for s, _ in hits if s < 200), default=0)
    if hits and hits[0][0] >= 1000:  # an exact name: only close company
        share = 0.8
    return [item for score, item in hits if score >= 200 or score >= best * share][:most]


def _places(tree: dict):
    for area in tree["areas"]:
        for category in area["categories"]:
            for group in category["groups"]:
                for tool in group["tools"]:
                    yield tool, area, category, group


@lru_cache
def _tools() -> Index:
    return Index([{**t, "group": g["slug"], "path": [a["slug"], c["slug"], g["slug"]], "titles": [a["title"], c["title"], g["title"]],
                   "text": [(t["name"], 4), (t["words"], 3), (g["title"], 3), (t["note"], 2), (t["use"], 1), (c["title"], 1.6), (g["note"], 1), (a["title"], 0.6), (" ".join(TYPES.get(k, k) for k in t["types"]), 1)]}
                  for t, a, c, g in _places(toolbox.load())])


@lru_cache
def _lessons() -> Index:
    return Index([{**t, "path": [p["slug"], g["slug"]], "titles": [p["title"], g["title"]],
                   "text": [(t["name"], 5), (t["words"], 3), (p["title"], 3), (t["note"], 2), (g["title"], 2)]}
                  for p in toolbox.load()["education"] for g in p["groups"] for t in g["tools"]])


@lru_cache
def _learn() -> dict:
    return json.loads((Path(__file__).parent / "static" / "learn.json").read_text(encoding="utf-8"))


def find_value(text: str) -> tuple[str, str, str, str]:
    """Looks for an address, hash or similar in the text. Returns its type, its clean form, the other words, and any problem with it."""
    text = re.sub(r"\bhxxp", "http", text.strip(), flags=re.I)
    text = re.sub(r"\s?[\[({](?:\.|dot)[\])}]\s?", ".", text, flags=re.I).replace("[@]", "@").replace("[:]", ":")
    for part in (text, *SPACED.findall(text), *text.split()):
        link = LINK.fullmatch(part)
        candidate = ((link[1] or link[2]) if link else part.strip("\"'<>()[]{},;!? ")).rstrip(".:")
        candidate = re.sub(r"^((?:\d+\.){3}\d+):\d+$", r"\1", candidate)
        candidate = re.sub(r"(?<=[\d:])/\d{1,3}$", "", candidate)  # a range, such as 8.8.8.0/24: start with its first address
        if not candidate:
            continue
        kind = "username" if re.fullmatch(r"@[\w.-]{2,64}", candidate) else detect(candidate)
        if kind == "domain" and not link and candidate.split("/")[0].rsplit(".", 1)[-1].lower() in FILES:
            continue
        if kind not in EXACT and not candidate.startswith("@") and not (kind == "aircraft" and candidate.isupper()):
            continue
        rest = text.replace(part, " ", 1)
        try:
            return kind, normalise(kind, candidate), rest, ""
        except BadTarget as exc:
            return kind, "", rest, str(exc)
    if re.fullmatch(r"\d{10,15}", text):
        return "phone", "", "", "If that is a phone number, start with + and the country code, such as +1 202 555 0143."
    return "", "", text, ""


def _kinds(kind: str, value: str) -> tuple:
    """What a tool has to accept to be of use. A site for Ethereum knows nothing about a Bitcoin address."""
    return (kind, "ethereum" if value.lower().startswith("0x") else "bitcoin") if kind == "crypto" else (kind,)


def _public(item: dict, kinds: tuple = (), value: str = "") -> dict:
    link = next((item["links"][k] for k in kinds if k in item["links"]), None)
    return {"name": item["name"], "note": item["note"], "use": item["use"], "access": item["access"], "path": item["path"], "titles": item["titles"],
            "url": link.replace("{q}", quote(value, safe="")) if link else item["url"], "filled": bool(link)}


def _named(names: tuple) -> list[dict]:
    return [_public(i) for n in names for i in _tools().items if i["name"] == n]


def for_value(kind: str, value: str) -> list[dict]:
    """Every tool that accepts this kind of value, with the value filled in where the tool allows it.

    First the best tool of each sub-category, then the second best of each, and so on. The page shows only the start of a long
    list, and that way the start covers who owns it, whether it is dangerous, what else belongs to it and so on.
    """
    kinds, turns, found = _kinds(kind, value), {}, []
    for tool in _tools().items:  # in the order of the files, so the best of a sub-category comes by first
        if set(kinds) & set(tool["types"]):
            # The flight sites open a registration (N628TS). A hex code (A835AF) has to be pasted into their search box.
            item = _public(tool, () if kind == "aircraft" and ICAO.match(value) else kinds, value)
            job = (*tool["path"], item["filled"])
            turns[job] = turns.get(job, 0) + 1
            found.append((turns[job], tool["rank"], item))
    return [item for _, _, item in sorted(found, key=lambda f: f[:2])]


def _guides_for(kind: str, text: str) -> list[dict]:
    found = [p for p in _learn()["playbooks"] if (kind in p["types"] if kind else GUIDES[p["title"]].search(text))]
    return [{"name": p["title"], "question": p["question"], "slug": toolbox.slug(p["title"])} for p in found[:2]]


def _lessons_for(rest: str, typing: str, learning: bool, enough: bool) -> list[dict]:
    """Courses stay out of the way unless you ask to learn, name one, or no tool fits."""
    topic = TEACH_ME.sub(" ", rest.lower())
    terms = words(topic)
    if not terms:
        return [_public(i) for i in _lessons().items if i["path"][1] == "start-here"] if learning else []
    hits = _lessons().search(terms, typing, topic)
    return [_public(i) for i in _relevant(hits if learning or not enough else [h for h in hits if h[0] >= 200], 0.4, 12)]


def _meaning(terms: list[str]) -> dict | None:
    """The glossary entry for a short question such as "what is siem". The longest match wins."""
    found = [(len(words(part)), word, meaning) for word, meaning in _learn()["words"] for part in re.split(r", | and ", word)
             if words(part) and set(words(part)) <= set(terms)]
    if not found or len(terms) > 2:
        return None
    _, word, meaning = max(found, key=lambda f: f[0])
    return {"word": word, "meaning": meaning}


def find(text: str) -> dict:
    kind, value, rest, problem = find_value(text)
    learning = bool(LEARN.search(text.lower()))
    plain = LEARN.sub(" ", rest.lower()) if learning else rest.lower()
    extra = [w for pattern, more in PHRASES if pattern.search(plain) for w in words(more)]
    terms = words(plain) + extra
    last = re.search(r"[a-z0-9]+$", plain)
    typing = last[0] if last and not extra and last[0] not in STOP else ""
    tools, named = [], []
    if value:
        tools = for_value(kind, value)
        if terms:  # "who owns 8.8.8.8": of the tools that accept it, keep those that do this job
            able = {t["name"] for t in tools}
            wanted = [i["name"] for i in _relevant([h for h in _tools().search(terms, typing) if h[1]["name"] in able], 0.3, 40)]
            tools = sorted((t for t in tools if t["name"] in wanted), key=lambda t: wanted.index(t["name"])) or tools
        same = [i for s, i in _tools().search([], raw=text) if s >= 200]  # "crt.sh" is a domain and also a tool
        own = [i for i in _tools().items if kind == "domain" and f".{urlsplit(i['url']).hostname}".endswith(f".{value}")]
        named = [_public(i) for i in same or (own if len(own) < 4 else [])]  # more than that, and the site only hosts them
    elif GROUP.search(plain):
        tools, terms = _named(GROUPS), words("threat group")
    elif terms:
        areas = {w for a in toolbox.load()["areas"] for w in words(a["title"])} if learning else ()  # "osint courses" is not a search for tools
        tools = [_public(i) for i in _relevant(_tools().search([t for t in terms if t not in areas], typing, plain), 0.45, 12)]
    if re.search(r"\bfree\b", text, re.I):
        tools = [t for t in tools if t["access"] in toolbox.FREE]
    education = [] if value else _lessons_for(rest, typing, learning, bool(tools) or not terms)
    names = [] if value or problem or tools or education or len("".join(terms)) < 3 else _named(NAMES)
    return {"value": {"type": kind, "name": TYPES[kind], "value": value} if value else None, "problem": problem, "learning": learning,
            "meaning": None if value else _meaning(terms), "named": named, "tools": tools, "names": names, "education": education,
            "guides": _guides_for(kind if value else "", text.lower())}
