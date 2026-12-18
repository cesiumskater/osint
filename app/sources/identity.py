"""Emails and usernames. Public profile APIs and breach names only: no passwords, no people-search scraping."""
import hashlib
import re
from datetime import datetime, timezone

from .base import REGISTRY, Source, SourceError, expect, key, source  # every source here is free

SAME_NAME = "A matching username does not prove it is the same person."
SELF = "Written by the account holder; nobody has checked it."
ZONE = "Domain's own DNS zone"


@source("Mail DNS", "email", "A", sends="only the domain part of the address")
async def mail_dns(ctx, email):
    domain = email.split("@")[1]
    d = expect(await ctx.get("https://dns.google/resolve", params={"name": domain, "type": "MX"}), dict)
    if d.get("Status") not in (0, 3):
        raise SourceError(f"DNS error code {d.get('Status')}")
    hosts = [a["data"].split()[-1].rstrip(".").lower() for a in d.get("Answer") or [] if a.get("type") == 15]
    hosts = [h for h in hosts if h]
    for h in hosts:
        ctx.add("Mail server", h, ZONE, authoritative=True)
    ctx.add("Domain accepts mail", "yes" if hosts else "no", ZONE, single=True, authoritative=True,
            pivot={"type": "domain", "value": domain},
            note="" if hosts else "No mail server is published, so this address is unlikely to receive mail.")


@source("Gravatar", "email", "B", sends="a SHA-256 hash of the address")
async def gravatar(ctx, email):
    digest = hashlib.sha256(email.encode()).hexdigest()
    d = await ctx.get(f"https://api.gravatar.com/v3/profiles/{digest}")
    if d is None:
        return
    link = expect(d, dict).get("profile_url") or ""
    ctx.add("Account", "gravatar", "Gravatar", authoritative=True, link=link)
    ctx.add("Stated name", d.get("display_name"), None, note=SELF, link=link)
    ctx.add("Stated location", d.get("location"), None, note=SELF, link=link)
    for a in d.get("verified_accounts") or []:
        ctx.add("Linked account", a.get("url"), "Gravatar verification", link=link)


@source("OpenPGP key server", "email", "A")
async def openpgp(ctx, email):
    if await ctx.get(f"https://keys.openpgp.org/vks/v1/by-email/{email}"):
        ctx.add("Published PGP key", "yes", "keys.openpgp.org", single=True, authoritative=True,
                note="This server confirms an address before listing it, so the mailbox worked at that time.")


BREACH = "The address was in the data set. That does not prove its owner signed up."


def _breach_key(name):
    return re.sub(r"\W|com$", "", name.lower())


@source("XposedOrNot", "email", "C")
async def xposedornot(ctx, email):
    d = await ctx.get(f"https://api.xposedornot.com/v1/check-email/{email}")
    if d is None:
        return
    for group in expect(d, dict).get("breaches") or []:
        for name in group:
            ctx.add("In breach", name, "XposedOrNot index", note=BREACH, norm=_breach_key(name))


# --- usernames --------------------------------------------------------------
def platform(name, url, parse, missing=(404,), headers=None):
    """Register one public-profile API. parse(data) returns a dict of fields, or None if there is no account."""
    async def run(ctx, user):
        data = await ctx.get(url.format(u=user), missing=missing, headers=headers() if headers else None)
        if data:
            expect(data, (dict, list))
        p = parse(data) if data else None
        if not p:
            return
        tag, link = name.lower(), p["link"]
        ctx.add("Account", f"{tag}: {p.get('handle') or user}", name, authoritative=True, link=link, note=SAME_NAME)
        if p.get("created"):
            ctx.add("Account created", f"{tag}: {str(p['created'])[:10]}", name, authoritative=True, link=link)
        # Name, place and site are self-declared. The same text on two sites is consistency, not corroboration.
        ctx.add("Stated name", p.get("name"), None, note=SELF, link=link)
        ctx.add("Stated location", p.get("location"), None, note=SELF, link=link)
        ctx.add("Stated website", p.get("site"), None, note=SELF, link=link)
        for account in p.get("linked") or []:
            ctx.add("Linked account", account, f"{name} profile", link=link, note=f"Claimed on the {name} profile.")
    REGISTRY.append(Source(name, ("username",), "B", "the username", run))


def _date(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).date().isoformat() if seconds else None


def _gh_headers():
    return {"Authorization": f"Bearer {key('GITHUB_TOKEN')}"} if key("GITHUB_TOKEN") else {}


def _link(site, handle):
    return [f"{site}: {handle.lower()}"] if handle else []


platform("GitHub", "https://api.github.com/users/{u}", lambda d: {
    "handle": d["login"], "link": d["html_url"], "created": d.get("created_at"), "name": d.get("name"),
    "location": d.get("location"), "site": d.get("blog"),
    "linked": _link("twitter", d.get("twitter_username"))}, headers=_gh_headers)

platform("GitLab", "https://gitlab.com/api/v4/users?username={u}", lambda d: {
    "handle": d[0]["username"], "link": d[0]["web_url"], "name": d[0].get("name")})

platform("Codeberg", "https://codeberg.org/api/v1/users/{u}", lambda d: {
    "handle": d["login"], "link": d["html_url"], "created": d.get("created"), "name": d.get("full_name"),
    "location": d.get("location"), "site": d.get("website")})

platform("Docker Hub", "https://hub.docker.com/v2/users/{u}/", lambda d: {
    "handle": d.get("username") or d.get("orgname"),
    "link": f"https://hub.docker.com/u/{d.get('username') or d.get('orgname')}",
    "created": d.get("date_joined"), "name": d.get("full_name"), "location": d.get("location")})

platform("Hacker News", "https://hacker-news.firebaseio.com/v0/user/{u}.json", lambda d: {
    "handle": d["id"], "link": f"https://news.ycombinator.com/user?id={d['id']}", "created": _date(d.get("created"))})

platform("DEV", "https://dev.to/api/users/by_username?url={u}", lambda d: {
    "handle": d["username"], "link": f"https://dev.to/{d['username']}", "name": d.get("name"),
    "location": d.get("location"), "site": d.get("website_url"),
    "linked": _link("twitter", d.get("twitter_username")) + _link("github", d.get("github_username"))})

platform("Mastodon.social", "https://mastodon.social/api/v1/accounts/lookup?acct={u}", lambda d: {
    "handle": d["acct"], "link": d["url"], "created": d.get("created_at"), "name": d.get("display_name"),
    "linked": [re.sub(r"<[^>]+>", "", f["value"]).strip() for f in d.get("fields") or [] if f.get("verified_at")]})

platform("Bluesky", "https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor={u}.bsky.social", lambda d: {
    "handle": d["handle"], "link": f"https://bsky.app/profile/{d['handle']}", "created": d.get("createdAt"),
    "name": d.get("displayName")}, missing=(400, 404))

platform("Lichess", "https://lichess.org/api/user/{u}", lambda d: None if d.get("disabled") else {
    "handle": d["username"], "link": f"https://lichess.org/@/{d['username']}",
    "created": _date((d.get("createdAt") or 0) / 1000), "name": (d.get("profile") or {}).get("realName"),
    "location": (d.get("profile") or {}).get("location")})

platform("Chess.com", "https://api.chess.com/pub/player/{u}", lambda d: {
    "handle": d["username"], "link": d["url"], "created": _date(d.get("joined")), "name": d.get("name"),
    "location": d.get("location")})


@source("Keybase", "username", "B", sends="the username")
async def keybase(ctx, user):
    d = expect(await ctx.get("https://keybase.io/_/api/1.0/user/lookup.json", params={
        "usernames": user, "fields": "basics,profile,proofs_summary"}), dict)
    if (d.get("status") or {}).get("code"):
        raise SourceError(str(d["status"].get("desc") or "lookup failed"))
    for u in d.get("them") or []:
        if not u:
            continue
        handle, profile = u["basics"]["username"], u.get("profile") or {}
        link = f"https://keybase.io/{handle}"
        ctx.add("Account", f"keybase: {handle}", "Keybase", authoritative=True, link=link, note=SAME_NAME)
        ctx.add("Stated name", profile.get("full_name"), None, note=SELF, link=link)
        ctx.add("Stated location", profile.get("location"), None, note=SELF, link=link)
        for p in (u.get("proofs_summary") or {}).get("all") or []:
            if p.get("state") == 1:
                ctx.add("Linked account", f"{p['proof_type']}: {p['nametag'].lower()}", "Keybase signed proof",
                        link=p.get("proof_url") or link,
                        note="Keybase reports a signed statement posted from both accounts, so one person controlled both.")


platform("Hugging Face", "https://huggingface.co/api/users/{u}/overview", lambda d: None if not d.get("user") else {
    "handle": d["user"], "link": f"https://huggingface.co/{d['user']}", "created": d.get("createdAt"), "name": d.get("fullname")})

platform("Launchpad", "https://api.launchpad.net/1.0/~{u}", lambda d: {
    "handle": d["name"], "link": d["web_link"], "created": d.get("date_created"), "name": d.get("display_name")})

platform("Codeforces", "https://codeforces.com/api/user.info?handles={u}", lambda d: {
    "handle": d["result"][0]["handle"], "link": f"https://codeforces.com/profile/{d['result'][0]['handle']}",
    "created": _date(d["result"][0].get("registrationTimeSeconds")),
    "name": " ".join(x for x in (d["result"][0].get("firstName"), d["result"][0].get("lastName")) if x),
    "location": ", ".join(x for x in (d["result"][0].get("city"), d["result"][0].get("country")) if x)}, missing=(400, 404))


def _wikipedia(d):
    u = d["query"]["users"][0]
    return None if "userid" not in u else {
        "handle": u["name"], "created": u.get("registration"),
        "link": f"https://en.wikipedia.org/wiki/Special:Contributions/{u['name'].replace(' ', '_')}"}


platform("Wikipedia", "https://en.wikipedia.org/w/api.php?action=query&list=users&ususers={u}&usprop=registration&format=json", _wikipedia)


@source("Disposable email list", "email", "B", sends="nothing about the target (downloads a public list)")
async def disposable_list(ctx, email):
    body = await ctx.feed("https://raw.githubusercontent.com/disposable-email-domains/disposable-email-domains/main/"
                          "disposable_email_blocklist.conf", ttl=24 * 3600)
    if email.split("@")[1] in body.decode().split():
        ctx.add("Throwaway address", "yes", "Community list on GitHub",
                note="Anyone can open this mailbox for a few minutes, so it says little about who used it.")


@source("Kickbox disposable check", "email", "C", sends="only the domain part of the address")
async def kickbox(ctx, email):
    d = expect(await ctx.get(f"https://open.kickbox.com/v1/disposable/{email.split('@')[1]}"), dict)
    if d.get("disposable"):
        ctx.add("Throwaway address", "yes", None, note="Kickbox does not state its sources, so it does not count as independent.")
