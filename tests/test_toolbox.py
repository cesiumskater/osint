"""The toolbox and education folders, the search over them, and the README built from them. No network."""
import json
import re
from urllib.parse import unquote, urlsplit

import pytest

from app import finder, toolbox
from scripts import build_readme

BOX = toolbox.load()
TOOLS = [t for a in BOX["areas"] for c in a["categories"] for g in c["groups"] for t in g["tools"]]
COURSES = [t for p in BOX["education"] for g in p["groups"] for t in g["tools"]]
PAGES = sorted([*toolbox.ROOT.glob("toolbox/**/*.md"), *toolbox.ROOT.glob("education/*.md")])
README = (toolbox.ROOT / "README.md").read_text(encoding="utf-8")


def names(text):
    found = finder.find(text)
    return [t["name"] for t in found["named"] + found["tools"]]


def test_nothing_is_missing_and_nothing_is_listed_twice():
    assert len(TOOLS) >= 300
    for key in ("name", "url"):
        for group in (TOOLS, COURSES):
            assert len({t[key].lower().rstrip("/") for t in group}) == len(group)
        assert not {t[key] for t in TOOLS} & {t[key] for t in COURSES}  # tools and courses are kept apart


def test_menus_can_list_the_sub_categories_with_commas():
    titles = [g["title"] for a in BOX["areas"] for c in a["categories"] for g in c["groups"]]
    assert not [t for t in titles if "," in t]  # "VPNs, proxies and Tor, Subdomains": where does one end?
    for area in BOX["areas"]:
        for page in area["categories"]:
            assert 2 <= len(page["groups"]) <= 7 and all(2 <= len(g["tools"]) <= 7 for g in page["groups"]), page["title"]


def test_tools_and_courses_use_their_own_labels():
    assert {t["access"] for t in TOOLS} == {"free", "free account", "(paid tool)"}
    assert {t["access"] for t in COURSES} == {"free", "free account", "(paid)"}
    assert all(t["use"] and t["use"][0].islower() and t["use"][-1] != "." for t in TOOLS)
    assert all(t["note"][-1] != "." for t in TOOLS + COURSES)  # the app and the README add the full stop


def test_no_prices_anywhere():  # prices, plans and limits change, so nobody should have to keep them up to date
    price = re.compile(r"[$€£]|\b(pric\w+|cost\w*|cheap\w*|subscri\w+|trials?|tiers?|quotas?|per (month|year|user|seat)|paid plan|free plan)\b", re.I)
    for t in TOOLS + COURSES:
        assert not price.search(f"{t['note']} {t['use']}"), t["name"]


def test_rows_are_in_order_in_the_files():
    """Free with a lot of data, paid with a lot, free with some, paid with some. GitHub shows the files as they are."""
    for area in BOX["areas"]:
        for page in area["categories"]:
            text = (toolbox.ROOT / "toolbox" / area["slug"] / f"{page['slug']}.md").read_text(encoding="utf-8")
            assert re.findall(r"^\| (?:\*\*)?\[([^\]]+)\]", text, re.M) == [t["name"] for g in page["groups"] for t in g["tools"]]


def test_every_file_is_in_the_menu_and_every_link_works():
    for folder in {p.parent for p in PAGES if p.parent.name != "toolbox"}:
        assert set(toolbox._index(folder)[2]) == {p.name for p in folder.glob("*.md")} - {"README.md"}
    for page in [*PAGES, toolbox.ROOT / "README.md"]:
        for link in re.findall(r"\]\((?!https?:)([^)\s]+)\)", re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.S)):
            file, _, anchor = link.partition("#")
            target = (page.parent / file) if file else page
            assert target.is_file(), f"{page.name}: {link}"
            assert not anchor or anchor in build_readme.anchors(target.read_text(encoding="utf-8")).values(), f"{page.name}: {link}"


def test_other_peoples_collections_are_credited_in_education_only():
    theirs = ("analystrecon.com", "denniskeefe.me", "ko-fi.com", "osintframework.com")
    for site in theirs:
        assert not [t["name"] for t in TOOLS if site in t["url"]]
        assert [t["name"] for t in COURSES if site in t["url"]]


def test_the_browser_never_gets_the_ranking():
    assert not {'"rank"', '"words"'} & set(re.findall(r'"\w+"', json.dumps(toolbox.menu()) + json.dumps(finder.find("who owns this website"))))


@pytest.mark.parametrize("row", [
    "| [X](http://x.org/) | free | n | do it |",                    # not https
    "| [X](https://x.org/) | cheap | n | do it |",                  # unknown label
    "| [X](https://x.org/) | free | n | |",                         # no use case
    "| [X](https://www.whoxy.com/) | free | n | do it |",           # charges for access
    "| [X](https://pimeyes.com/) | (paid tool) | n | do it |",      # face search
    "| [X](https://x.org/) | free | n | do it <!-- planet --> |",   # not a kind of value
    "| [X](https://x.org/) | free | n | do it <!-- ip `https://x.org/` --> |",  # nowhere to put the value
])
def test_bad_rows_are_refused(row):
    with pytest.raises(ValueError, match="page.md line 3"):
        toolbox.parse(f"# T\n## G\n{row}", "page.md")


def test_playbooks_name_tools_that_exist():
    known = {t["name"] for t in TOOLS}
    steps = [s[0] for p in finder._learn()["playbooks"] for s in p["steps"]]
    named = {n for s in steps if (m := re.search(r" \(([^)]+)\)$", s)) for n in m[1].split(", ")}
    assert named and named <= known, named - known
    assert set(finder.GROUPS + finder.NAMES) <= known


# What people ask, and the tools that should be near the top of the answer.
@pytest.mark.parametrize("question, wanted, within", [
    ("who owns this website", {"ICANN Lookup"}, 1),
    ("who really owns this company", {"Sayari", "ICIJ Offshore Leaks", "OpenCorporates"}, 3),
    ("find subdomains", {"Subfinder", "crt.sh"}, 1),
    ("what else is hosted on this server", {"ViewDNS"}, 1),
    ("find accounts by username", {"Maigret", "Sherlock"}, 2),
    ("search old tweets", {"X advanced search"}, 1),
    ("is this company real", {"UK Companies House", "OpenCorporates"}, 2),
    ("someone scammed me with bitcoin", {"Chainabuse"}, 1),
    ("check for sanctions", {"OpenSanctions", "OFAC sanctions search"}, 2),
    ("reverse image search", {"Google Images", "TinEye", "Yandex Images"}, 3),
    ("read photo metadata", {"ExifTool"}, 1),
    ("time of day from shadows", {"SunCalc"}, 1),
    ("track a private jet", {"ADS-B Exchange"}, 1),
    ("is this car stolen", {"NICB VINCheck"}, 1),
    ("save a web page as evidence", {"Save Page Now", "ArchiveWeb.page"}, 2),
    ("is this link safe", {"URLhaus", "urlscan.io", "VirusTotal"}, 3),
    ("is this email phishing", {"Sublime EML Analyzer"}, 1),
    ("domains that look like mine", {"dnstwist"}, 1),
    ("open ports on an ip", {"Shodan", "Censys"}, 2),
    ("what does this file do", {"Triage", "Hybrid Analysis", "ANY.RUN", "Joe Sandbox"}, 3),
    ("reverse engineer a program", {"Ghidra"}, 1),
    ("track ransomware groups", {"Ransomware.live", "RansomLook"}, 2),
    ("has my email been in a breach", {"Have I Been Pwned"}, 1),
    ("which vulnerabilities should i patch first", {"CISA KEV catalog", "EPSS", "VulnCheck"}, 3),
    ("threat intelligence platform", {"MISP", "OpenCTI"}, 2),
    ("hunt for lateral movement", {"Threat Hunter Playbook", "BloodHound Community Edition", "Hayabusa"}, 3),
    ("convert sigma to splunk", {"Detection Studio"}, 1),
    ("free siem", {"Wazuh", "Security Onion", "Elastic Security"}, 3),
    ("analyze windows event logs", {"Hayabusa", "Chainsaw"}, 2),
    ("active directory attack paths", {"BloodHound Community Edition"}, 1),
    ("memory forensics", {"Volatility 3"}, 1),
    ("analyze a pcap", {"Wireshark"}, 1),
    ("beaconing", {"RITA"}, 1),
    ("test my detections", {"Atomic Red Team", "Apache Caldera"}, 2),
    ("decode base64", {"CyberChef"}, 1),
    ("shodan", {"Shodan"}, 1), ("virus total", {"VirusTotal"}, 1), ("virustotal.com", {"VirusTotal"}, 1), ("hibp", {"Have I Been Pwned"}, 1),
    ("malt", {"Maltego"}, 1), ("satelite", {"Google Earth", "Copernicus Browser", "Planet"}, 3), ("shodna", {"Shodan"}, 1),  # half a word, and typing mistakes
    ("APT28", {"MITRE ATT&CK Groups"}, 1), ("volt typhoon", {"MITRE ATT&CK Groups"}, 1),
])
def test_search_understands_the_question(question, wanted, within):
    assert wanted & set(names(question)[:within]), names(question)


@pytest.mark.parametrize("text, kind, value", [
    ("8.8.8.8", "ip", "8.8.8.8"), ("evil-site[.]com", "domain", "evil-site.com"), ("hxxps://Evil[.]example[.]com/login?x=1", "domain", "evil.example.com"),
    ("who owns 8.8.8.8?", "ip", "8.8.8.8"), ("jane@example.com", "email", "jane@example.com"), ("CVE-2021-44228", "cve", "CVE-2021-44228"),
    ("@octocat", "username", "octocat"), ("44d88612fea8a8f36de82e1278abb02f", "hash", "44d88612fea8a8f36de82e1278abb02f"),
    ("evil[.]com/files/setup.exe", "domain", "evil.com"), ("http://office-update.zip/", "domain", "office-update.zip"),
    ("8.8.8.0/24", "ip", "8.8.8.0"), ("who called me from (202) 555-0143?", "phone", "+12025550143"), ("what is at 48.8584, 2.2945", "place", "48.85840,2.29450"),
])
def test_search_recognizes_values(text, kind, value):
    r = finder.find(text)
    assert (r["value"]["type"], r["value"]["value"]) == (kind, value) and r["tools"]
    assert all(kind in t["types"] for t in TOOLS if t["name"] in names(text))
    if kind not in ("username", "phone"):  # no site opens with one of these filled in
        assert any(t["filled"] and value.lower() in unquote(t["url"]).lower() for t in r["tools"])


@pytest.mark.parametrize("value", ["8.8.8.8", "example.com"])
def test_a_pasted_value_starts_with_the_best_tool_for_each_job(value):
    """Dozens of tools take an address or a domain. The page shows ten first, so those have to answer different questions."""
    for filled in (True, False):
        found = [t for t in finder.find(value)["tools"] if t["filled"] is filled]
        jobs = [tuple(t["path"]) for t in found]
        first = jobs[:len(set(jobs))]
        assert len(set(first)) == len(first) and len(found) > len(first)
        ranks = {t["name"]: t["rank"] for t in TOOLS}
        assert [ranks[t["name"]] for t in found[:len(first)]] == sorted(ranks[t["name"]] for t in found[:len(first)])


def test_a_bitcoin_address_never_opens_a_site_for_ethereum():
    row = "| [{0}](https://{0}.org/) | free | n | do it <!-- {0} `https://{0}.org/{{q}}` --> |"
    page = toolbox.parse("# T\n## G\n" + "\n".join(row.format(coin) for coin in toolbox.COINS))
    assert [list(t["links"]) for t in page["groups"][0]["tools"]] == [["bitcoin"], ["ethereum"]]
    coins = {"bitcoin": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "ethereum": "0xde0B295669a9FD93d5F28D9Ec85E40f4cb697BAe"}
    for coin, value in coins.items():
        (other,) = set(coins) - {coin}
        shown = {t["name"]: t for t in finder.find(value)["tools"]}
        assert {t["name"] for t in TOOLS if "crypto" in t["types"] or coin in t["types"]} == set(shown)
        assert not {t["name"] for t in TOOLS if other in t["types"]} & set(shown)
        assert all(value.lower() in shown[t["name"]]["url"].lower() for t in TOOLS if coin in t["links"])


def test_aircraft_hex_codes_are_not_put_where_a_registration_belongs():
    assert any(t["filled"] for t in finder.for_value("aircraft", "N628TS"))
    assert not any(t["filled"] for t in finder.for_value("aircraft", "A835AF"))


def test_search_answers_after_every_letter_of_a_link():
    """The page asks as you type, so half a link is a normal question."""
    for link, host in (("hxxps://evil[.]example[.]com/login", "evil.example.com"), ("http://[2001:4860:4860::8888]", "2001:4860:4860::8888"),
                       ("[a report](https://example.com/a_(b))", "example.com"), ("https://user:pa]ss@example.com:8443/?q=[1]", "example.com")):
        for end in range(1, len(link) + 1):
            finder.find(link[:end])
        assert finder.find(link)["value"]["value"] == host


def test_search_explains_values_it_cannot_use_and_leaves_file_names_alone():
    assert "private" in finder.find("192.168.1.1")["problem"] and not names("192.168.1.1")
    assert "country code" in finder.find("2025550143")["problem"]
    assert finder.find("invoice.pdf")["value"] is None


@pytest.mark.parametrize("question, guide", [
    ("who owns this website", "Check a website"), ("i think this online store is fake", "Check a website"), ("is this email phishing", "Check a suspicious email"),
    ("is this supplier under sanctions", "Research a company"), ("find accounts by username", "Follow a username"), ("suspicious ip in my logs", "Triage a security alert"),
    ("where was this photo taken", "Find where a photo was taken"), ("follow stolen crypto", "Trace a crypto scam payment"), ("used car history", "Check a vehicle before buying"),
    ("which vulnerabilities should i patch first", "Decide which flaw to patch first"), ("what else is hosted on this server", "Pivot from one indicator to the rest"),
    ("APT28", "Profile a threat group"), ("hunt for lateral movement", "Run your first threat hunt"), ("jane@example.com", "Check a suspicious email"),
    ("decode base64", None), ("reverse image search", None), ("share indicators with partners", None), ("find subdomains of a company", None), ("", None),
])
def test_a_step_by_step_guide_comes_only_with_a_question_it_answers(question, guide):
    assert [g["name"] for g in finder.find(question)["guides"]][:1] == ([guide] if guide else [])


def test_every_playbook_can_be_found():
    assert set(finder.GUIDES) == {p["title"] for p in finder._learn()["playbooks"]}


def test_search_cannot_be_used_to_build_a_bad_link():
    url = next(t["url"] for t in finder.for_value("company", 'x"><script>&q=../..') if t["filled"])
    assert not set('"<> ') & set(url) and "%3Cscript%3E" in url and url.count("&q=") == 0


def test_education_stays_out_of_the_way_until_asked():
    assert not finder.find("track ransomware groups")["education"]
    asked = finder.find("how do i become a threat hunter")
    assert asked["learning"] and asked["education"][0]["path"][0] == "threat-hunter" and not asked["tools"]
    assert finder.find("osint courses")["education"] and finder.find("which certs for cti")["education"]
    for text in ("certificate transparency", "ssl certificates of a website"):  # not a wish to study
        assert names(text)[0] == "crt.sh" and not finder.find(text)["learning"]
    assert finder.find("what is a siem")["meaning"]["word"] == "SIEM"


def test_free_means_free_and_unknown_names_get_a_next_step():
    assert "(paid tool)" in {t["access"] for t in finder.find("siem")["tools"]}
    assert "(paid tool)" not in {t["access"] for t in finder.find("free siem")["tools"]}
    unknown = finder.find("cobalt strike")
    assert not unknown["tools"] and [t["name"] for t in unknown["names"]] == list(finder.NAMES)
    assert finder.find("")["tools"] == finder.find("the")["names"] == []


def test_readme_matches_the_folders():
    assert build_readme.build(README) == README, "Run: python scripts/build_readme.py"
    lines = re.findall(r"^- \*\*\[[^\]]+\]\(https://\S+\)\*\*.*: .+\. Use it to .+\.$", README, re.M)
    assert len(lines) == len(TOOLS)


def test_docker_copies_the_folders_and_the_readme_cleans_up_only_this_app():
    docker, ignore = ((toolbox.ROOT / f).read_text(encoding="utf-8") for f in ("Dockerfile", ".dockerignore"))
    for folder in ("app", "toolbox", "education"):
        assert f"COPY {folder} ./{folder}\n" in docker and f"!{folder}\n" in ignore
    assert ignore.startswith("*\n")  # nothing else gets in, such as .env or data/
    # The app runs as its own user. Files keep the permissions they had on the computer that built the image, and some Linux
    # computers make them private, so the build has to open them up: after the last copy, and while it is still root.
    assert docker.rindex("\nCOPY ") < docker.index("\nRUN chmod -R a+rX /srv\n") < docker.index("\nUSER app\n")
    starts = re.findall(r"^docker compose up .*$", README, re.M)
    assert len(starts) == 2 and all("--wait" in s for s in starts)  # without it, Docker says "Started" while the app is crashing
    deletes = re.findall(r"^docker (?:image prune|rm) .*$", README, re.M)
    assert len(deletes) == 3 and all('--filter "label=com.docker.compose.project=osint"' in d for d in deletes)
    assert not re.search(r"^docker (system|volume|container|network) prune", README, re.M)  # these reach into other projects


def test_links_go_to_each_tools_own_site():
    for t in TOOLS + COURSES:
        assert urlsplit(t["url"]).hostname not in ("bit.ly", "t.co", "tinyurl.com", "start.me")
        for address in t["links"].values():
            assert address.count("{q}") == 1
