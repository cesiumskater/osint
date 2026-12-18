# OSINT Workbench

A private, self-hosted app for learning and doing authorized open-source research, using free sources only. Look something up once, and it asks many public
sources at the same time, shows where they agree or conflict, and keeps the evidence.

## Start it

You need Docker.

```
git clone https://github.com/cesiumskater/osint.git
cd osint
docker compose up -d --build
```

Open <http://localhost:8088>. No API keys are needed. To add some, copy `.env.example` to `.env`, fill in what you have,
and run `docker compose up -d` again. The **Sources** page shows what each key adds.

To use another port, set `PORT` in `.env`. To stop the app, run `docker compose down`. Your cases stay in the
`workbench-data` volume.

## What it does

| Page | Use |
|---|---|
| **Cases** | Each case records a purpose, your authorization and an optional scope. Lookups outside the scope need a written reason. |
| **Lookup** | Domain, IP, network (AS number), email, username, company, phone number, CVE, file hash, VIN, MAC address, aircraft, coordinates, Bitcoin or Ethereum address. Each result suggests what to do next and where the boundaries are. |
| **Learn** | The research process, playbooks that show how tools feed each other, ethical boundaries, practice cases and a glossary. |
| **Map** | Earthquakes matched between USGS and EMSC, natural events, disaster alerts, US severe weather, heat detections, live aircraft near the map center, and IP locations from a case. |
| **CVE triage** | Paste any text with CVEs to sort them by exploitation, severity and likelihood. |
| **Toolbox** | Free sites to check by hand, grouped by what you are starting with. |
| **Activity** | A log of every lookup. Entries are chained by hash, so edits show. |

A case exports as a Markdown report or as JSON, including conflicts and sources that failed.

## Free only

Nothing here costs money. Every optional key comes from a free account. `app/config.py` lists services that charge for
access, and the app refuses to contact them. `app/toolbox.py` does the same for links. Some free sites also sell upgrades;
you never need one.

## How to read results

| Status | Meaning |
|---|---|
| **Corroborated** | Two or more independent origins agree. |
| **Authoritative** | One origin, and it is the official record for that fact, such as a domain registry for a registration date. |
| **Lead** | Not independently confirmed. Verify it. |
| **Conflict** | Sources disagree about something that has one answer. |

Agreement is counted by **origin**, not by tool. crt.sh and Cert Spotter both read the Certificate Transparency logs, so
together they count once. A source that does not say where its data comes from is shown but never counted.

Ratings such as `B1` pair source reliability (A best, E worst) with confirmation (1 best, 5 worst). The source letters
are judgment calls made in `app/sources/`; change them if you disagree.

In the coverage table, `nothing found` means the source answered and had no record. `failed`, `partial` and `skipped`
are gaps in coverage, not negative results.

## Limits

- **Passive only.** The app never contacts or scans the target. It does send the target's value to the services listed
  on the Sources page, so do not look up anything those services must not see.
- **A username match is not an identity match.** Neither is a company name on a sanctions list.
- **IP locations are estimates** of a network, not of a person.
- **Breach sources return breach names, dates and data types,** never passwords.
- **People-search sites are links only.** Nothing is scraped. Follow the FCRA, DPPA, GLBA and your local law.
- **Free services have quotas and terms.** Several are for non-commercial use. Check them before paid work.
- **There is no login.** The app listens on this computer only. Do not expose it to a network.
- **Hashes show that evidence has not changed since it was saved.** Someone with access to the data volume could rebuild
  the whole log, so for court use keep your own dated copies as well.
- **Deleting a case** removes its results, notes and evidence. The activity log keeps its entries, including targets.

## Develop

```
python -m venv .venv
.venv/Scripts/pip install -r requirements-dev.txt     # macOS/Linux: .venv/bin/pip
.venv/Scripts/python -m pytest
python main.py                                        # run without Docker
python scripts/smoke.py                               # check every source live, against a running app
```

To add a source, write one function in `app/sources/` with the `@source` decorator. Give each fact an honest `origin`:
the place the data was first recorded, or `None` if you cannot tell. Add sites to `app/toolbox.txt`. Free ones only.

See `NOTICE.md` for third-party credits.
