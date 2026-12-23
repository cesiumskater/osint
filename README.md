# OSINT Workbench

A private, self-hosted app for open-source intelligence (OSINT), threat intelligence and threat hunting. Say what you are trying
to find out, and it shows you the right tools. Look something up once, and it asks many free public sources at the same time,
shows where they agree or conflict, and keeps the evidence.

Every tool below is free unless it says (paid tool). Where it says (free account), you have to sign up.

## Contents

- **[Run it in Docker](#run-it-in-docker)**: [First time](#first-time), [Update](#update), [Delete everything](#delete-everything)

<!-- contents: written by scripts/build_readme.py -->

- **[OSINT](#osint)**: Find and check facts about people, companies, places and websites.
  - [Domains and networks](#domains-and-networks): [Domain ownership](#domain-ownership), [IP addresses and networks](#ip-addresses-and-networks), [Subdomains and certificates](#subdomains-and-certificates), [History, technology and mail](#history-technology-and-mail)
  - [People and social media](#people-and-social-media): [Usernames](#usernames), [Email and phone](#email-and-phone), [Posts, channels and ads](#posts-channels-and-ads)
  - [Companies and money](#companies-and-money): [Company registers](#company-registers), [Hidden owners](#hidden-owners), [Cryptocurrency](#cryptocurrency)
  - [Sanctions, courts and records](#sanctions-courts-and-records): [Sanctions](#sanctions), [Courts and public records](#courts-and-public-records)
  - [Photos, video and documents](#photos-video-and-documents): [Find the original](#find-the-original), [Check and read files](#check-and-read-files)
  - [Places and transport](#places-and-transport): [Satellite images](#satellite-images), [On the ground](#on-the-ground), [Planes, ships and cars](#planes-ships-and-cars)
  - [Search, capture and casework](#search-capture-and-casework): [Search deeper](#search-deeper), [Save evidence](#save-evidence), [Automate and connect](#automate-and-connect), [Protect yourself](#protect-yourself)
- **[Threat intelligence](#threat-intelligence)**: Find out who is attacking, how they work, and what to do about it.
  - [Indicators](#indicators): [All-in-one lookups](#all-in-one-lookups), [IP reputation](#ip-reputation), [Links and email](#links-and-email)
  - [Attacker infrastructure](#attacker-infrastructure): [Internet scanners](#internet-scanners), [Passive DNS and command servers](#passive-dns-and-command-servers)
  - [Malware](#malware): [Sandboxes](#sandboxes), [Samples and families](#samples-and-families), [Take a file apart](#take-a-file-apart)
  - [Actors and reports](#actors-and-reports): [Actor profiles](#actor-profiles), [Reports and news](#reports-and-news)
  - [Ransomware, leaks and the dark web](#ransomware-leaks-and-the-dark-web): [Ransomware](#ransomware), [Breaches and leaked logins](#breaches-and-leaked-logins), [Dark web](#dark-web)
  - [Vulnerabilities and exploits](#vulnerabilities-and-exploits): [What to patch first](#what-to-patch-first), [Details and exploits](#details-and-exploits)
  - [Platforms and sharing](#platforms-and-sharing): [Threat intelligence platforms](#threat-intelligence-platforms), [Feeds and sharing groups](#feeds-and-sharing-groups)
- **[Threat hunting](#threat-hunting)**: Look for attackers who are already inside your own systems.
  - [Behavior and hunt ideas](#behavior-and-hunt-ideas): [Attacker behavior](#attacker-behavior), [Hunt ideas](#hunt-ideas), [Abused built-in tools](#abused-built-in-tools)
  - [Detection rules and queries](#detection-rules-and-queries): [Rule libraries](#rule-libraries), [Convert rules and scan files](#convert-rules-and-scan-files)
  - [Logs and identity](#logs-and-identity): [Log platforms](#log-platforms), [Windows event logs](#windows-event-logs), [Accounts and Microsoft 365](#accounts-and-microsoft-365)
  - [Endpoints and networks](#endpoints-and-networks): [Live computers](#live-computers), [Disk, memory and timelines](#disk-memory-and-timelines), [Network traffic](#network-traffic)
  - [Testing and analysis](#testing-and-analysis): [Test your detections](#test-your-detections), [Decode and document](#decode-and-document)
- **[Education](#education)**: [Become an OSINT analyst](education/osint-analyst.md), [Become a threat intelligence analyst](education/threat-intelligence-analyst.md), [Become a threat hunter](education/threat-hunter.md), [Communities and collections](education/communities-and-collections.md)

<!-- end of contents -->

- **[The workbench](#the-workbench)**: [Pages](#pages), [What costs money](#what-costs-money), [How to read results](#how-to-read-results), [Limits](#limits)
- **[Develop](#develop)**

## Run it in Docker

You need [Docker Desktop](https://docs.docker.com/get-started/get-docker/), or Docker Engine with Compose. The commands are the
same in PowerShell, macOS and Linux. Docker names everything after the folder, so if yours is not called `osint`, change that word
in the commands below.

### First time

```
git clone https://github.com/cesiumskater/osint.git
cd osint
docker compose up -d --build
```

Open <http://localhost:8088>. No API keys are needed. To add some, copy `.env.example` to `.env`, fill in what you have, and run
`docker compose up -d` again. The **Sources** page shows what each key adds. To use another port, set `PORT` in `.env`.

To stop the app and keep your cases, run `docker compose down`.

### Update

In the `osint` folder:

```
git pull
docker compose build --pull
docker compose up -d
docker image prune --force --filter "label=com.docker.compose.project=osint"
```

Your cases and keys stay. `--pull` also fetches security fixes for Python and Linux. The last command deletes the old image of
this app and touches no other.

### Delete everything

**This deletes every case, note, saved page and log entry in this app, for good.** Export what you want to keep first.

These work from any folder. They go by project name, so first check with `docker compose ls --all` that no other project of yours is
called `osint`.

```
docker rm --force --volumes $(docker ps --all --quiet --filter "label=com.docker.compose.project=osint")
docker compose --project-name osint down --volumes --rmi all
docker image prune --all --force --filter "label=com.docker.compose.project=osint"
```

That removes this app's containers, network, data volume and images, including any container that you started by hand with the Run
button in Docker Desktop. Everything else in Docker stays. If the first command says that it needs at least 1 argument, there were
no containers left, so carry on. Do not use `docker system prune` for this: it reaches into all your projects.

Each of these should now list nothing:

```
docker ps --all --filter "label=com.docker.compose.project=osint"
docker volume ls --filter "label=com.docker.compose.project=osint"
docker image ls --filter "label=com.docker.compose.project=osint"
```

Your keys are in the `.env` file, so delete the folder too. Run `cd ..`, then `Remove-Item -Recurse -Force osint` in PowerShell,
or `rm -rf osint` on macOS and Linux. Deleting does not overwrite the disk, so if a key matters, also revoke it at the site that
gave it to you.

**Optional: the build cache.** Docker keeps one cache for all your projects. It can still hold a copy of this app's public code,
but never your cases or keys. This clears whatever no image is using. Your other containers, images and volumes stay, and their
next build takes a little longer.

```
docker builder prune --force
```

Docker also remembers the names of past builds. `docker buildx history ls` lists them, and `docker buildx history rm` with a build
ID forgets one.

<!-- tools: written by scripts/build_readme.py -->

## OSINT

Find and check facts about people, companies, places and websites.

### Domains and networks

Who runs a site or an address, what else they run, and what it used to say.

#### Domain ownership

- **[ICANN Lookup](https://lookup.icann.org/)**: The official registration record (WHOIS), with registrar, dates and name servers. Use it to check whether a shop that claims 20 years in business registered its domain last month.
- **[ViewDNS](https://viewdns.info/)**: Reverse WHOIS, reverse IP and past IP addresses in one place. Use it to see which other sites sit on the same server as a suspicious one.
- **[DomainTools](https://www.domaintools.com/)** (paid tool): Years of past WHOIS, hosting and passive DNS records, with risk scores. Use it to find who registered a domain before the details were hidden.

#### IP addresses and networks

- **[RIPEstat](https://stat.ripe.net/)**: Who holds an address or network, its routing history and its abuse contact. Use it to find out who should get your abuse report.
- **[IPinfo](https://ipinfo.io/)**: Location, network owner, and whether it is hosting, a VPN or mobile. Use it to tell whether a login came from a home connection or a data center.
- **[Spur](https://spur.us/)** (free account): Names the VPN or residential proxy service behind an address. Use it to explain a login that came from the wrong country.

#### Subdomains and certificates

- **[crt.sh](https://crt.sh/)**: Every logged certificate for a domain, which reveals its subdomains. Often slow. Use it to find a forgotten test server or login page.
- **[Subfinder](https://github.com/projectdiscovery/subfinder)**: Collects subdomains from many passive sources. Runs on your computer. Use it to list what a company has online before a security review.
- **[SecurityTrails](https://securitytrails.com/)** (paid tool): Past DNS and WHOIS records, and subdomains. Use it to find where a site was hosted before it moved behind a protection service.

#### History, technology and mail

- **[Wayback Machine](https://web.archive.org/)**: Old versions of pages, back to 1996. Use it to prove what a page said before it was changed or deleted.
- **[BuiltWith](https://builtwith.com/)**: Technology a site uses now and used before, and sites that share its tracking codes. Use it to connect two sites that share one analytics code.
- **[MXToolbox](https://mxtoolbox.com/SuperTool.aspx)**: Mail servers, SPF, DKIM and DMARC records, and blocklist checks. Use it to see whether scammers could send email that seems to come from your domain.

[Back to contents](#contents)

### People and social media

Accounts and public posts tied to a name, username, email address or phone number.

> Use only for a lawful purpose tied to your case. The same name does not prove the same person. Leave relatives and children out unless they are truly part of the question.

#### Usernames

- **[Maigret](https://github.com/soxoj/maigret)**: Checks a username on a very long list of sites and collects what each profile says. Runs on your computer. Use it to list accounts that may belong to one person, then check each by hand.
- **[Sherlock](https://github.com/sherlock-project/sherlock)**: Checks a username on 400+ sites. Runs on your computer. Use it to see where else a scammer uses the same username.
- **[OSINT Industries](https://www.osint.industries/)** (paid tool): Accounts tied to an email address, phone number or username, checked live. Use it to learn which services an unknown email address is signed up to.

#### Email and phone

- **[Epieos](https://epieos.com/)**: Public profiles tied to an email address or phone number. Use it to see whether an email address belongs to a real, active person.
- **[Hunter](https://hunter.io/)** (free account): A company's email pattern and published addresses. Use it to learn how a company writes its email addresses, so a fake one stands out.

#### Posts, channels and ads

- **[Reddit](https://www.reddit.com/search/)**: Public posts and comments by an account. Use it to read what an account has said about a topic over the years.
- **[X advanced search](https://x.com/search-advanced)** (free account): Filters posts by words, account, date and engagement. Use it to find the first posts about an event, before the news had it.
- **[LinkedIn](https://www.linkedin.com/)** (free account): Work history, staff lists and company pages. People may see that you looked. Use it to check whether a recruiter really works where they say.
- **[TGStat](https://tgstat.com/)**: Finds Telegram channels, their growth and their most-shared posts. Use it to find where a rumor or a leak first spread on Telegram.
- **[Meta Ad Library](https://www.facebook.com/ads/library/)**: Ads running on Facebook and Instagram, and the pages behind them. Use it to collect the ads behind a fake shop or a political campaign.

[Back to contents](#contents)

### Companies and money

Whether a company is real, who owns it, and where the money went.

#### Company registers

- **[SEC full-text search](https://www.sec.gov/edgar/search/)**: The full text of US company filings since 2001. Use it to find every filing that mentions a supplier, a product or a breach.
- **[UK Companies House](https://find-and-update.company-information.service.gov.uk/)**: The official UK register, with directors, owners and filings. Use it to see who directs a British company, and what else they run.
- **[OpenCorporates](https://opencorporates.com/)**: Company registers from around the world in one search. Use it to check that a company exists in the country it claims.

#### Hidden owners

- **[ICIJ Offshore Leaks](https://offshoreleaks.icij.org/)**: Offshore companies from the Panama, Paradise and Pandora Papers. Being listed is not evidence of wrongdoing. Use it to look for an offshore company behind a property or a contract.
- **[OCCRP Aleph Pro](https://aleph.occrp.org/)** (free account): Records and leaks gathered by investigative reporters. You apply for access. Use it to search registries, court files and leaks from many countries together.
- **[Sayari](https://sayari.com/)** (paid tool): Ownership and trade links across countries, drawn as a network. Use it to trace a supplier back to an owner who is under sanctions.

#### Cryptocurrency

- **[Blockchair](https://blockchair.com/)**: Searches many blockchains at once. Use it to check the balance and history of the address in a ransom note.
- **[Arkham](https://arkm.com/)** (free account): Puts names to wallets and follows the flow of funds. Labels can be wrong. Use it to see which exchange received the stolen coins.
- **[Chainalysis](https://www.chainalysis.com/)** (paid tool): Blockchain tracing used by police, banks and exchanges. Use it to follow a payment through many wallets in a case that may go to court.
- **[Chainabuse](https://www.chainabuse.com/)**: Scam reports sent in by victims. Use it to see whether other victims reported the same wallet.

[Back to contents](#contents)

### Sanctions, courts and records

Official lists and records you can cite.

> Records mix up people who share a name. Never use them for decisions about jobs, credit or housing.

#### Sanctions

- **[OpenSanctions](https://www.opensanctions.org/)**: Sanctions and watchlists from many countries in one search. Use it to screen a new customer or supplier by name.
- **[OFAC sanctions search](https://sanctionssearch.ofac.treas.gov/)**: The official US list, with near matches and aliases. Use it to confirm a possible match against the official US record.

#### Courts and public records

- **[CourtListener](https://www.courtlistener.com/)**: US federal filings and opinions, including documents shared from PACER. Use it to find lawsuits and bankruptcies before you sign a contract.
- **[judyrecords](https://www.judyrecords.com/)**: Hundreds of millions of US court cases, including state and county. Use it to look for a state or county case that federal sites do not show.
- **[PACER](https://pacer.uscourts.gov/)** (paid tool): Every US federal court filing. Use it to get every document in a federal case, not only the ones others shared.
- **[LexisNexis Accurint](https://lexisnexisrisk.com/en-us/law-enforcement-public-safety/products/accurint-for-law-enforcement)** (paid tool): Address history, assets and associates. For vetted professionals with a permitted purpose. Use it to confirm a person's past addresses in a licensed investigation.

[Back to contents](#contents)

### Photos, video and documents

Where a file came from, and whether it is what it claims to be.

> Face-search sites are left out on purpose. They identify strangers without consent and are often wrong. Uploading a file can make it public, so never upload confidential material.

#### Find the original

- **[Google Images](https://images.google.com/)**: Matching and similar pictures, and text inside them. Use it to find where a product or profile photo was copied from.
- **[TinEye](https://tineye.com/)**: Finds the oldest known copy of a picture. Use it to show that a photo of today's news is years old.
- **[Yandex Images](https://yandex.com/images/)**: Strong at matching places and objects. Do not use it to identify people. Use it to match a building or street scene that other engines miss.

#### Check and read files

- **[ExifTool](https://exiftool.org/)**: Reads hidden data in photos, video and documents on your own computer, the safest way. Use it to check when and where a photo was taken before you trust it.
- **[InVID-WeVerify](https://www.invid-project.eu/tools-and-services/invid-verification-plugin/)**: Browser add-on that splits a video into frames you can search. Use it to search a viral clip frame by frame for its first upload.
- **[Google Pinpoint](https://journaliststudio.google.com/pinpoint/about)** (free account): Makes thousands of documents, images and recordings searchable. Use it to search a thousand scanned pages for one name.

[Back to contents](#contents)

### Places and transport

Where something happened, what the place looked like, and what passed through.

#### Satellite images

- **[Google Earth](https://earth.google.com/web/)**: Satellite images and 3D terrain, with past years to compare. Use it to see what a place looked like before and after a claimed event.
- **[Copernicus Browser](https://browser.dataspace.copernicus.eu/)**: Dated Sentinel images of any place, every few days. Use it to look for smoke, floods or burned ground on an exact date.
- **[Planet](https://www.planet.com/)** (paid tool): Near-daily images of most places, in high detail. Use it to watch a construction site or a border crossing day by day.

#### On the ground

- **[Google Maps](https://www.google.com/maps)**: Maps, businesses and dated street photos. Use it to match a shop sign or a road layout to a photo.
- **[Overpass Turbo](https://overpass-turbo.eu/)**: Finds every mapped place that matches a description you write as a query. Use it to find every bridge in a region that has a church and a railway beside it.
- **[SunCalc](https://www.suncalc.org/)**: Sun position and shadow length for any place and time. Use it to test whether the shadows in a photo fit the time it claims.
- **[WiGLE](https://wigle.net/)** (free account): Where Wi-Fi networks were seen. Do not use it to find a person's home. Use it to find which city the network name in a screenshot points to.

#### Planes, ships and cars

- **[ADS-B Exchange](https://globe.adsbexchange.com/)**: Live and past flights, without hiding aircraft on request. Use it to see where a company jet or a military plane has been.
- **[MarineTraffic](https://www.marinetraffic.com/)**: Live ship positions and port calls. Use it to see which ships are near a port or a damaged cable.
- **[NICB VINCheck](https://www.nicb.org/vincheck)**: US theft and total-loss records. Use it to check a used car for theft or total loss before you buy it.

[Back to contents](#contents)

### Search, capture and casework

The everyday kit: search well, save proof, connect facts and stay safe.

#### Search deeper

- **[Google Hacking Database](https://www.exploit-db.com/google-hacking-database)**: Ready-made searches that surface exposed files and pages. Use it to check whether your own company left files or login pages open to search.
- **[GitHub code search](https://github.com/search)** (free account): Public code that mentions a domain, name or key. Use it to find passwords or keys that developers published by mistake.

#### Save evidence

- **[Save Page Now](https://web.archive.org/save)**: Makes a dated, public copy in the Wayback Machine. Use it to keep proof of a post before it disappears.
- **[ArchiveWeb.page](https://archiveweb.page/)**: Records pages exactly as you browse them, on your own computer. Use it to save a page that only shows after you scroll or log in.
- **[Hunchly](https://hunch.ly/)** (paid tool): Saves every page you visit in a case, so nothing is lost. Use it to show a court how you found each page, and when.

#### Automate and connect

- **[SpiderFoot](https://github.com/smicallef/spiderfoot)**: Runs over 200 checks on one target and links the results. Runs on your computer. Use it to get a first picture of everything tied to a domain.
- **[Maltego](https://www.maltego.com/)** (free account): Draws links between people, domains and companies, pulling in data as you go. Use it to map how the people, sites and companies in a case connect.

#### Protect yourself

- **[Tor Browser](https://www.torproject.org/download/)**: Hides your address from the sites you visit, and opens onion sites. Use it to look at a suspect's site without showing your own address.
- **[Authentic8 Silo](https://www.authentic8.com/)** (paid tool): A disposable cloud browser that hides who and where you are. Use it to open a hostile site without risk to your own computer.

[Back to contents](#contents)

## Threat intelligence

Find out who is attacking, how they work, and what to do about it.

### Indicators

Check an address, link, file hash or email before you act on it.

> Treat live links and files as dangerous. Look up a hash instead of uploading the file, and write links as hxxp://example[.]com so nobody clicks them.

#### All-in-one lookups

- **[VirusTotal](https://www.virustotal.com/)**: Verdicts from dozens of security engines, with related files and domains. Uploads are shared. Use it to decide in a minute whether an alert deserves more of your time.
- **[LevelBlue OTX](https://otx.alienvault.com/)** (free account): Community reports that mention your indicator. Formerly AlienVault OTX. Use it to see which campaign an address from your logs was linked to.
- **[Google Threat Intelligence](https://cloud.google.com/security/products/threat-intelligence)** (paid tool): VirusTotal's full data joined with Mandiant's research on attackers. Use it to learn which group uses the malware you just found.
- **[Recorded Future](https://www.recordedfuture.com/)** (paid tool): Risk scores and context from technical, open and dark web sources. Use it to rank a long list of indicators by risk.

#### IP reputation

- **[GreyNoise](https://viz.greynoise.io/)**: Tells mass scanning apart from attacks aimed at you. Use it to clear the alerts about scanners that hit everyone.
- **[AbuseIPDB](https://www.abuseipdb.com/)**: Attack reports from other defenders. Use it to check an address that keeps failing to log in.

#### Links and email

- **[urlscan.io](https://urlscan.io/)**: Screenshots and past scans of a page. New scans are public unless you change that. Use it to see what the link in a suspicious text message really opens.
- **[URLhaus](https://urlhaus.abuse.ch/browse/)**: Links that are spreading malware now. Use it to check whether a download link is known to deliver malware.
- **[Sublime EML Analyzer](https://analyzer.sublime.security/)**: Runs a saved email through detection rules and says what looks wrong. Use it to show a colleague why an email is phishing.
- **[dnstwist](https://dnstwist.it/)**: Finds registered look-alikes of a domain. Use it to find fake versions of your domain before your customers do.

[Back to contents](#contents)

### Attacker infrastructure

From one address or domain to everything else the same people run.

#### Internet scanners

- **[Shodan](https://www.shodan.io/)** (free account): Open services, banners and known flaws on any address. Use it to see what your own network shows to the internet.
- **[Censys](https://platform.censys.io/)** (free account): A second, independent scan, strong on certificates and history. Use it to find other servers that use the same certificate as a known bad one.
- **[FOFA](https://en.fofa.info/)** (free account): A scanner from China, with its own coverage and device fingerprints. Use it to find more servers that show the same fake login page.

#### Passive DNS and command servers

- **[Validin](https://www.validin.com/)** (free account): DNS history, certificates and page content, built for pivoting. Use it to go from one phishing domain to the rest of the campaign.
- **[Silent Push](https://www.silentpush.com/)** (free account): DNS and web data for finding attacker sites early. Use it to find attacker domains that are set up but not yet in use.
- **[Hunt.io](https://hunt.io/)** (paid tool): Tracks live command servers and open attacker folders. Use it to see the files an attacker left on an open server.

[Back to contents](#contents)

### Malware

Find out what a file does without running it on your own machine.

> Uploads can become public. Look up the hash first, and never upload a file that holds private data.

#### Sandboxes

- **[Triage](https://tria.ge/)** (free account): Runs files and links, then pulls out the malware's own settings. Use it to get the command server's address out of a malware sample.
- **[Hybrid Analysis](https://hybrid-analysis.com/)**: Behavior reports on files and links, searchable by hash. Use it to see what an email attachment would have done.
- **[ANY.RUN](https://any.run/)** (free account): Lets you click inside the sandbox while the sample runs. Use it to click through a fake installer to see what happens next.
- **[Joe Sandbox](https://www.joesandbox.com/)** (free account): Very detailed reports for Windows, macOS and Linux files. Use it to get a report detailed enough to write detections from.

#### Samples and families

- **[Malpedia](https://malpedia.caad.fkie.fraunhofer.de/)**: Malware families, with the reports that describe them. Use it to learn what other vendors call a malware family.
- **[MalwareBazaar](https://bazaar.abuse.ch/browse/)**: Malware samples to search by hash, family or tag. Use it to get a fresh sample of a family to study in your lab.

#### Take a file apart

- **[Ghidra](https://github.com/NationalSecurityAgency/ghidra)**: The NSA's reverse engineering suite, open to everyone. Use it to find out how a program hides, or how it talks to its server.
- **[capa](https://github.com/mandiant/capa)**: Says in plain terms what a program is able to do. Use it to decide whether an unknown program is worth taking apart.
- **[REMnux](https://remnux.org/)**: A Linux system with malware analysis tools ready to use. Use it to set up a safe analysis lab in an afternoon.

[Back to contents](#contents)

### Actors and reports

Who the groups are, what they did, and what others have written.

#### Actor profiles

- **[MITRE ATT&CK Groups](https://attack.mitre.org/groups/)**: Known groups, with the techniques and software each one uses. Use it to list the techniques of a group that targets your industry.
- **[ETDA Threat Group Cards](https://apt.etda.or.th/cgi-bin/aptgroups.cgi)**: Profiles of groups, with their other names, targets and operations. Use it to find out that two reports describe the same group.

#### Reports and news

- **[ORKL](https://orkl.eu/)**: A searchable library of public threat reports. Use it to find every public report that mentions a tool or a group.
- **[The DFIR Report](https://thedfirreport.com/)**: Real intrusions told step by step, with detections. Use it to learn what an intrusion looks like, from first click to ransom note.
- **[CISA advisories](https://www.cisa.gov/news-events/cybersecurity-advisories)**: Official US alerts, with techniques and indicators. Use it to turn an official warning into checks for your own network.
- **[Feedly Threat Intelligence](https://feedly.com/)** (paid tool): Gathers reports and pulls out actors, malware and indicators. Use it to follow hundreds of sources without reading them all.

[Back to contents](#contents)

### Ransomware, leaks and the dark web

Who claims to have been hit, what has leaked, and where it is sold.

> Claims by criminals can be lies. Never download leaked data, and never log in with a leaked password.

#### Ransomware

- **[Ransomware.live](https://www.ransomware.live/)**: Live victim claims, group profiles, ransom notes and negotiations. Use it to check whether a supplier has appeared on a leak site.
- **[RansomLook](https://www.ransomlook.io/)**: Watches ransomware leak sites and markets, with an open API. Use it to confirm a claim you saw on another tracker.

#### Breaches and leaked logins

- **[Have I Been Pwned](https://haveibeenpwned.com/)**: Which breaches include an email address, and whether a password has leaked. Use it to find out which breach exposed an address, and what was taken.
- **[Hudson Rock](https://www.hudsonrock.com/free-tools)**: Whether a company's staff or customers were infected by password-stealing malware. Use it to find out whether an infected home computer leaked company logins.
- **[Intelligence X](https://intelx.io/)** (free account): Searches leaks, pastes and the dark web. Results can hold stolen data, so read and do not keep. Use it to see whether your domain appears in a leak or a paste.
- **[SpyCloud](https://spycloud.com/)** (paid tool): Stolen logins and malware infections tied to your organization. Use it to reset stolen logins before someone uses them.

#### Dark web

- **[Flashpoint](https://flashpoint.io/)** (paid tool): Forum, market and chat monitoring, with analysts behind it. Use it to learn when access to your company is offered for sale.
- **[deepdarkCTI](https://github.com/fastfire/deepdarkCTI)**: A maintained list of dark web and Telegram sources. Use it to find the forum or channel where a group posts.

[Back to contents](#contents)

### Vulnerabilities and exploits

Which flaws matter today, and why.

#### What to patch first

- **[CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)**: Flaws confirmed as exploited, with US government patch dates. Use it to choose which of 500 open flaws to fix this week.
- **[VulnCheck](https://www.vulncheck.com/)** (free account): A wider list of exploited flaws, with proof. Use it to catch flaws that are being exploited but are not on CISA's list.
- **[ramen-cve](https://github.com/cesiumskater/CTI-CTH-Ramen-Budget)**: Full CVE pipeline: STIX, Sigma, YARA and scheduling. Runs on your computer. Use it to sort a scanner report and get detection rules for the worst of it.
- **[EPSS](https://www.first.org/epss/)**: How likely a flaw is to be exploited soon. Use it to decide between two flaws with the same severity score.

#### Details and exploits

- **[NVD](https://nvd.nist.gov/)**: NIST's scores, affected products and references. Use it to look up which versions of a product are affected.
- **[Exploit-DB](https://www.exploit-db.com/)**: An archive of public exploits and proof-of-concept code. Use it to see whether ready-made attack code exists for a flaw.

[Back to contents](#contents)

### Platforms and sharing

Store what you learn, get it from others, and pass it on.

#### Threat intelligence platforms

- **[MISP](https://www.misp-project.org/)**: Store, link and share indicators with other organizations. You host it. Use it to share indicators with partners without emailing spreadsheets.
- **[OpenCTI](https://filigran.io/products/opencti)**: Links actors, campaigns and indicators in one knowledge base. You host it. Use it to show how one campaign connects actors, malware and victims.

#### Feeds and sharing groups

- **[abuse.ch](https://abuse.ch/)** (free account): Feeds of malware links, samples and command servers. Use it to block known malware sites at your own firewall.
- **[National Council of ISACs](https://www.nationalisacs.org/)**: Finds the sharing group for your industry. Use it to find the group that warns hospitals, banks or utilities like yours.

[Back to contents](#contents)

## Threat hunting

Look for attackers who are already inside your own systems.

### Behavior and hunt ideas

What attackers do, and where to start looking.

#### Attacker behavior

- **[MITRE ATT&CK](https://attack.mitre.org/)**: Known attacker techniques, with how to detect them and who uses them. Use it to name what you saw in words every other analyst knows.
- **[ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/)**: Color in the ATT&CK matrix to show coverage or compare groups. Use it to show a manager which techniques you cannot detect yet.

#### Hunt ideas

- **[HEARTH](https://hearth.thorcollective.com/)**: Hundreds of hunt ideas from the community, ready to borrow. Use it to pick your next hunt when you have an hour and no idea.
- **[Threat Hunter Playbook](https://threathunterplaybook.com/)**: Full hunts, from the idea to working queries. Use it to watch how an experienced hunter works through a question.

#### Abused built-in tools

- **[LOLBAS](https://lolbas-project.github.io/)**: Windows programs that attackers misuse, with example commands. Use it to check whether a Windows program in an alert is being misused.
- **[GTFOBins](https://gtfobins.org/)**: The same idea for Linux and Unix. Use it to see why an ordinary Linux command in your logs may not be harmless.

[Back to contents](#contents)

### Detection rules and queries

Ready-made searches, and tools to write your own.

#### Rule libraries

- **[Sigma rules](https://github.com/SigmaHQ/sigma)**: Thousands of detection rules that work with most log systems. Use it to start from a tested rule instead of a blank page.
- **[Elastic detection rules](https://github.com/elastic/detection-rules)**: Elastic's own rules, with notes on how to investigate each one. Use it to learn how to investigate an alert, not only how to raise one.
- **[Splunk Security Content](https://research.splunk.com/)**: Splunk's searches, grouped into stories about real attacks. Use it to load searches for a threat that is in the news.
- **[Microsoft Sentinel content](https://github.com/Azure/Azure-Sentinel)**: Detections and hunting queries from Microsoft and the community. Use it to find a ready query for Microsoft 365 or Azure logs.

#### Convert rules and scan files

- **[Detection Studio](https://detection.studio/)**: Write Sigma rules in the browser and convert them for most log systems. Use it to turn one Sigma rule into a query for your own system.
- **[YARA Forge](https://yarahq.github.io/)**: One tested bundle of public YARA rules. Use it to scan a folder of suspicious files with rules others have tested.

[Back to contents](#contents)

### Logs and identity

Collect events in one place, then ask them questions.

#### Log platforms

- **[Security Onion](https://securityonionsolutions.com/software)**: Network and host monitoring with case tracking, ready to install. Use it to build a home lab, or a small company's first monitoring.
- **[Wazuh](https://wazuh.com/)**: Open-source SIEM with an agent for each computer. Use it to watch the computers in a small office for signs of attack.
- **[Elastic Security](https://www.elastic.co/security)**: Search, detection and endpoint protection that you can host yourself. Use it to search logs from many systems in one place.
- **[Splunk](https://www.splunk.com/)** (paid tool): The best-known log search platform. Use it to follow one user or address through every log a large company keeps.
- **[Microsoft Sentinel](https://www.microsoft.com/en-us/security/business/siem-and-xdr/microsoft-sentinel)** (paid tool): Cloud SIEM for Microsoft and other sources. Use it to hunt across Microsoft 365, Azure and other logs together.

#### Windows event logs

- **[Hayabusa](https://github.com/Yamato-Security/hayabusa)**: Turns Windows logs into one timeline of suspicious events. Use it to get an overview of an infected computer's logs in minutes.
- **[Chainsaw](https://github.com/WithSecureLabs/chainsaw)**: Searches Windows logs fast, using Sigma rules. Use it to check one exported log file when you have no SIEM.
- **[Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)**: Adds detailed process, network and file events to Windows logs. Use it to record which program started which, so there is something to hunt in later.

#### Accounts and Microsoft 365

- **[BloodHound Community Edition](https://github.com/SpecterOps/BloodHound)**: Draws the paths from an ordinary account to full control. Use it to find the one permission that would hand an intruder everything.
- **[Microsoft Extractor Suite](https://github.com/invictus-ir/Microsoft-Extractor-Suite)**: Collects Microsoft 365 and Entra logs for an investigation. Use it to see what an intruder did in a stolen mailbox.

[Back to contents](#contents)

### Endpoints and networks

What happened on a computer, and what crossed the wire.

#### Live computers

- **[Velociraptor](https://docs.velociraptor.app/)**: Hunts across thousands of computers and collects evidence. Use it to ask 500 computers whether one file exists on any of them.
- **[osquery](https://osquery.io/)**: Ask a computer about itself in SQL. Use it to list every program that starts by itself across your machines.
- **[CrowdStrike Falcon](https://www.crowdstrike.com/en-us/platform/endpoint-security/)** (paid tool): Endpoint protection with searchable activity records. Use it to trace an alert back to the process that started it.

#### Disk, memory and timelines

- **[Eric Zimmerman's tools](https://ericzimmerman.github.io/)**: Reads the traces Windows keeps of programs, files and folders. Use it to show which programs ran on a computer, and when.
- **[Volatility 3](https://github.com/volatilityfoundation/volatility3)**: Finds processes, connections and hidden code in a memory image. Use it to find malware that never touched the disk.
- **[Autopsy](https://www.autopsy.com/)**: Examines a disk image in a normal window. Use it to recover deleted files from a copy of a drive.
- **[KAPE](https://www.kroll.com/en/services/cyber/incident-response-recovery/kroll-artifact-parser-and-extractor-kape)**: Collects and reads key Windows evidence in minutes. Check its license before client work. Use it to collect the key evidence before a computer is wiped.

#### Network traffic

- **[Wireshark](https://www.wireshark.org/)**: Reads captured traffic packet by packet. Use it to see exactly what a device sent, and to whom.
- **[Zeek](https://zeek.org/)**: Turns traffic into clear logs of every connection. Use it to keep a searchable record of every connection without storing all the traffic.
- **[Suricata](https://suricata.io/)**: Matches traffic against rules, and can block it. Use it to raise an alert when known bad traffic crosses your network.
- **[RITA](https://github.com/activecm/rita)**: Finds machines that call out on a steady beat. Use it to spot malware that checks in every few minutes for weeks.

[Back to contents](#contents)

### Testing and analysis

Prove that a detection works, then decode and write up what you found.

> Run attack simulations only on systems you own or may test.

#### Test your detections

- **[Atomic Red Team](https://www.atomicredteam.io/)**: Short tests, each built to trigger one ATT&CK technique. Use it to test whether one detection really fires.
- **[Apache Caldera](https://caldera.apache.org/)**: Runs a whole attack chain by itself. Formerly MITRE Caldera. Use it to see how far a simulated intruder gets before anyone notices.
- **[Security Datasets](https://securitydatasets.com/)**: Logs recorded during simulated attacks, ready to query. Use it to practice hunting when you have no attack logs of your own.

#### Decode and document

- **[CyberChef](https://gchq.github.io/CyberChef/)**: Decodes, decrypts and converts almost anything, inside your own browser. Use it to decode a scrambled PowerShell command from an alert.
- **[DFIR-IRIS](https://www.dfir-iris.org/)**: Shared case notes, timelines and evidence for incidents. You host it. Use it to keep a team's notes and evidence straight during an incident.

[Back to contents](#contents)

<!-- end of tools -->

## Education

Courses, books and practice sites, kept apart from the tools. They belong to the people who made them, so every link goes to the
author's own page or shop. Each path runs in order: start, build skills, practice, then prove it.

<!-- education: written by scripts/build_readme.py -->

- **[Become an OSINT analyst](education/osint-analyst.md)**: Find public information, check it, and report it so that someone can act on it. [Start here](education/osint-analyst.md#start-here), [Build skills](education/osint-analyst.md#build-skills), [Practice](education/osint-analyst.md#practice), [Prove it](education/osint-analyst.md#prove-it).
- **[Become a threat intelligence analyst](education/threat-intelligence-analyst.md)**: Explain who is attacking, how they work, and what to do about it. [Start here](education/threat-intelligence-analyst.md#start-here), [Build skills](education/threat-intelligence-analyst.md#build-skills), [Practice](education/threat-intelligence-analyst.md#practice), [Prove it](education/threat-intelligence-analyst.md#prove-it).
- **[Become a threat hunter](education/threat-hunter.md)**: Look for the attackers that no alarm caught. [Start here](education/threat-hunter.md#start-here), [Build skills](education/threat-hunter.md#build-skills), [Practice](education/threat-hunter.md#practice), [Prove it](education/threat-hunter.md#prove-it).
- **[Communities and collections](education/communities-and-collections.md)**: People to learn with, and tool collections kept by others. [Communities](education/communities-and-collections.md#communities), [Collections by other people](education/communities-and-collections.md#collections-by-other-people), [Look after yourself](education/communities-and-collections.md#look-after-yourself).

<!-- end of education -->

[Back to contents](#contents)

## The workbench

The app is more than a list of links. It can do the first round of looking up for you.

### Pages

| Page | Use |
|---|---|
| **Home** | Describe what you want to know, name a tool, or paste an address, link, email or hash. The results change as you type. |
| **OSINT, Threat intelligence, Threat hunting** | The tools below, one menu for each. They come from the `toolbox` folder. |
| **Education** | Career paths, from first steps to professional, and the built-in guide: the research process, playbooks, ethical boundaries, practice cases and a glossary. |
| **Cases** | Each case records a purpose, your authorization and an optional scope. Lookups outside the scope need a written reason. |
| **Lookup** | Domain, IP, network (AS number), email, username, company, phone number, CVE, file hash, VIN, MAC address, aircraft, coordinates, Bitcoin or Ethereum address. Each result suggests what to do next and where the boundaries are. |
| **CVE triage** | Paste any text with CVEs to sort them by exploitation, severity and likelihood. |
| **Map** | Earthquakes matched between USGS and EMSC, natural events, disaster alerts, US severe weather, heat detections, live aircraft near the map center, and IP locations from a case. |
| **Sources** | Every source the lookups use, and what each one is told. |
| **Activity** | A log of every lookup. Entries are chained by hash, so edits show. |

A case exports as a Markdown report or as JSON, including conflicts and sources that failed.

### What costs money

Lookups never do. Every optional key comes from a free account. `app/config.py` lists services that charge for access, and the
app refuses to contact them.

The tool list also names paid tools that are worth knowing, marked (paid tool). It never shows prices, because they change.

### How to read results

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

### Limits

- **Passive only.** The app never contacts or scans the target. It does send the target's value to the services listed
  on the Sources page, so do not look up anything those services must not see.
- **The search stays here.** What you type on the home page is not saved or sent anywhere. A link that opens with your value
  filled in does send it to that site.
- **A username match is not an identity match.** Neither is a company name on a sanctions list.
- **IP locations are estimates** of a network, not of a person.
- **Breach sources return breach names, dates and data types,** never passwords.
- **Face-search and consumer people-search sites are left out.** With the rest, follow the FCRA, DPPA, GLBA and your local law.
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
python scripts/check_links.py                         # find tool links that moved or died
```

To add, change or remove a tool, edit its row in the `toolbox` folder. [toolbox/README.md](toolbox/README.md) explains the format.
Then run `python scripts/build_readme.py` to update this page.

To add a source for lookups, write one function in `app/sources/` with the `@source` decorator. Give each fact an honest `origin`:
the place the data was first recorded, or `None` if you cannot tell. Free ones only.

See `NOTICE.md` for third-party credits.
