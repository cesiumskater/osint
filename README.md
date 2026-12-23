# OSINT Workbench

A private, self-hosted app for open-source intelligence (OSINT), threat intelligence and threat hunting. Say what you are trying
to find out, and it shows you the right tools. Look something up once, and it asks many free public sources at the same time,
shows where they agree or conflict, and keeps the evidence.

Every tool below is free unless it says (paid tool). Where it says (free account), you have to sign up. The same tools are in the
[toolbox](toolbox/README.md) folder, one page for each category.

## Contents

- **[Run it in Docker](#run-it-in-docker)**: [First time](#first-time), [Update](#update), [If something goes wrong](#if-something-goes-wrong), [Delete everything](#delete-everything)

<!-- contents: written by scripts/build_readme.py -->

- **[OSINT](#osint)**, 145 tools: Find and check facts about people, companies, places and websites.
  - [Domains and networks](#domains-and-networks): [Domain ownership](#domain-ownership), [IP addresses and networks](#ip-addresses-and-networks), [VPNs and Tor](#vpns-and-tor), [Subdomains and certificates](#subdomains-and-certificates), [DNS and mail records](#dns-and-mail-records), [History and technology](#history-and-technology)
  - [People and social media](#people-and-social-media): [Usernames](#usernames), [Email addresses](#email-addresses), [Phone numbers](#phone-numbers), [Posts and profiles](#posts-and-profiles), [Channels and video](#channels-and-video), [Ads and trends](#ads-and-trends)
  - [Companies and money](#companies-and-money): [Company registers](#company-registers), [Hidden owners](#hidden-owners), [Nonprofits and trade](#nonprofits-and-trade), [Cryptocurrency](#cryptocurrency)
  - [Sanctions, courts and records](#sanctions-courts-and-records): [Sanctions](#sanctions), [Courts](#courts), [Government records](#government-records), [Records about people](#records-about-people)
  - [Photos, video and documents](#photos-video-and-documents): [Find the original](#find-the-original), [Check whether it is real](#check-whether-it-is-real), [Read documents](#read-documents)
  - [Places and transport](#places-and-transport): [Satellite images](#satellite-images), [Maps and street level](#maps-and-street-level), [Location and time clues](#location-and-time-clues), [Conflict and breaking events](#conflict-and-breaking-events), [Aircraft](#aircraft), [Ships](#ships), [Cars and trucks](#cars-and-trucks)
  - [Search, capture and casework](#search-capture-and-casework): [Search deeper](#search-deeper), [News and fact-checks](#news-and-fact-checks), [Save evidence](#save-evidence), [Automate and connect](#automate-and-connect), [Protect yourself](#protect-yourself)
- **[Threat intelligence](#threat-intelligence)**, 88 tools: Find out who is attacking, how they work, and what to do about it.
  - [Indicators](#indicators): [All-in-one lookups](#all-in-one-lookups), [IP reputation](#ip-reputation), [Links and phishing](#links-and-phishing), [Suspicious email](#suspicious-email)
  - [Attacker infrastructure](#attacker-infrastructure): [Internet scanners](#internet-scanners), [Passive DNS and command servers](#passive-dns-and-command-servers)
  - [Malware](#malware): [Sandboxes](#sandboxes), [Samples and families](#samples-and-families), [Take a file apart](#take-a-file-apart)
  - [Actors and reports](#actors-and-reports): [Actor profiles](#actor-profiles), [Reports](#reports), [Security news](#security-news)
  - [Ransomware, leaks and the dark web](#ransomware-leaks-and-the-dark-web): [Ransomware](#ransomware), [Breaches and leaked logins](#breaches-and-leaked-logins), [Dark web](#dark-web)
  - [Vulnerabilities and exploits](#vulnerabilities-and-exploits): [What to patch first](#what-to-patch-first), [Details about a flaw](#details-about-a-flaw), [Exploits](#exploits)
  - [Platforms and sharing](#platforms-and-sharing): [Threat intelligence platforms](#threat-intelligence-platforms), [Free feeds](#free-feeds), [Sharing and standards](#sharing-and-standards)
- **[Threat hunting](#threat-hunting)**, 73 tools: Look for attackers who are already inside your own systems.
  - [Behavior and hunt ideas](#behavior-and-hunt-ideas): [Attacker behavior](#attacker-behavior), [Hunt ideas](#hunt-ideas), [Abused built-in tools](#abused-built-in-tools)
  - [Detection rules and queries](#detection-rules-and-queries): [Rule libraries](#rule-libraries), [Write and convert rules](#write-and-convert-rules)
  - [Logs and identity](#logs-and-identity): [Log platforms](#log-platforms), [Windows event logs](#windows-event-logs), [Accounts and Microsoft 365](#accounts-and-microsoft-365), [Cloud accounts](#cloud-accounts)
  - [Endpoints and networks](#endpoints-and-networks): [Live computers](#live-computers), [Disk and memory forensics](#disk-and-memory-forensics), [Network traffic](#network-traffic), [Hunt across a network](#hunt-across-a-network)
  - [Testing and analysis](#testing-and-analysis): [Test your detections](#test-your-detections), [Practice data and traps](#practice-data-and-traps), [Decode and analyze](#decode-and-analyze), [Cases and automation](#cases-and-automation)
- **[Education](#education)**: [Become an OSINT analyst](education/osint-analyst.md), [Become a threat intelligence analyst](education/threat-intelligence-analyst.md), [Become a threat hunter](education/threat-hunter.md), [Communities and collections](education/communities-and-collections.md)

<!-- end of contents -->

- **[The workbench](#the-workbench)**: [Pages](#pages), [What costs money](#what-costs-money), [How to read results](#how-to-read-results), [Limits](#limits)
- **[Develop](#develop)**

## Run it in Docker

You need [Git](https://git-scm.com/downloads), and [Docker Desktop](https://docs.docker.com/get-started/get-docker/) or Docker Engine
with Compose. The commands are the same on Windows (in PowerShell), Fedora, other Linux and macOS. Docker names everything after the
folder, so if yours is not called `osint`, change that word in the commands below.

### First time

```
git clone https://github.com/cesiumskater/osint.git
cd osint
docker compose up -d --build --wait
```

The last line should say `Healthy`. Then open <http://localhost:8088>.

No API keys are needed. To add some, copy `.env.example` to `.env`, fill in what you have, and run `docker compose up -d --wait` again.
The **Sources** page shows what each key adds. To use another port, set `PORT` in `.env`.

To stop the app and keep your cases, run `docker compose down`.

### Update

In the `osint` folder:

```
git pull
docker compose build --pull
docker compose up -d --wait
docker image prune --force --filter "label=com.docker.compose.project=osint"
```

Your cases and keys stay. `--pull` also fetches security fixes for Python and Linux. The last command deletes the old image of
this app and touches no other.

### If something goes wrong

- **`destination path 'osint' already exists`**: you downloaded it before, and Git does not replace a folder. Run `cd osint`, then
  follow [Update](#update). Deleting the app in Docker does not delete this folder.
- **`command not found`, and your command now starts with `[200~`**: the terminal added that when you pasted, so nothing ran. Paste with
  Ctrl+Shift+V or a right-click, or type the command.
- **`is unhealthy`**: the app could not start. `docker compose logs --tail 20` shows why. If your copy is old, [update](#update) first.
- **`address already in use`** or **`port is already allocated`**: another program uses port 8088. Set another `PORT` in `.env`.
- **`permission denied` and `docker.sock`** (Docker Engine on Linux): put `sudo` in front of the `docker` commands, or follow
  [Docker's steps for Linux](https://docs.docker.com/engine/install/linux-postinstall/).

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
- **[Hurricane Electric BGP Toolkit](https://bgp.he.net/)**: A network's address ranges, neighbors and hosted names. Use it to list every address range that a hosting company runs.
- **[BGP.Tools](https://bgp.tools/)**: Who announces an address, and through whom. May ask you to sign in. Use it to see which networks carry the traffic of a shady hosting company.

#### VPNs and Tor

- **[Spur](https://spur.us/)** (free account): Names the VPN or residential proxy service behind an address. Use it to explain a login that came from the wrong country.
- **[Tor Relay Search](https://metrics.torproject.org/rs.html)**: Shows whether an address is a Tor relay now. Use it to explain a login or a scan that came through Tor today.
- **[ExoneraTor](https://metrics.torproject.org/exonerator.html)**: Shows whether an address was a Tor relay on a past date. Use it to check an address in an old log against the date of the entry.

#### Subdomains and certificates

- **[crt.sh](https://crt.sh/)**: Every logged certificate for a domain, which reveals its subdomains. Often slow. Use it to find a forgotten test server or login page.
- **[Subfinder](https://github.com/projectdiscovery/subfinder)**: Collects subdomains from many passive sources. Runs on your computer. Use it to list what a company has online before a security review.
- **[OWASP Amass](https://github.com/owasp-amass/amass)**: Maps an organization's domains and networks. Stay in passive mode unless you may scan. Use it to find the forgotten corners of a large network before an approved test.
- **[DNSDumpster](https://dnsdumpster.com/)**: DNS records and subdomains, drawn as a map. Use it to get a quick picture of a company's web, mail and name servers.
- **[SecurityTrails](https://securitytrails.com/)** (paid tool): Past DNS and WHOIS records, and subdomains. Use it to find where a site was hosted before it moved behind a protection service.

#### DNS and mail records

- **[MXToolbox](https://mxtoolbox.com/SuperTool.aspx)**: Mail servers, SPF, DKIM and DMARC records, and blocklist checks. Use it to see whether scammers could send email that seems to come from your domain.
- **[Google Admin Toolbox Dig](https://toolbox.googleapps.com/apps/dig/)**: Live DNS records in the browser. Use it to see which address a domain points to right now, without installing anything.

#### History and technology

- **[Wayback Machine](https://web.archive.org/)**: Old versions of pages, back to 1996. Use it to prove what a page said before it was changed or deleted.
- **[BuiltWith](https://builtwith.com/)**: Technology a site uses now and used before, and sites that share its tracking codes. Use it to connect two sites that share one analytics code.
- **[Web Check](https://web-check.xyz/)**: DNS, certificate, headers and technology on one page. Contacts the site itself. Use it to size up an unfamiliar online shop in a minute.
- **[PublicWWW](https://publicwww.com/)**: Searches the code of web pages, so one tracking ID can lead to sister sites. Use it to find every shop that loads the same card-stealing script.

[Back to contents](#contents)

### People and social media

Accounts and public posts tied to a name, username, email address or phone number.

> Use only for a lawful purpose tied to your case. The same name does not prove the same person. Leave relatives and children out unless they are truly part of the question.

#### Usernames

- **[Maigret](https://github.com/soxoj/maigret)**: Checks a username on a very long list of sites and collects what each profile says. Runs on your computer. Use it to list accounts that may belong to one person, then check each by hand.
- **[Sherlock](https://github.com/sherlock-project/sherlock)**: Checks a username on 400+ sites. Runs on your computer. Use it to see where else a scammer uses the same username.
- **[OSINT Industries](https://www.osint.industries/)** (paid tool): Accounts tied to an email address, phone number or username, checked live. Use it to learn which services an unknown email address is signed up to.
- **[WhatsMyName](https://whatsmyname.app/)**: Checks a username in the browser. Its site list was frozen in November 2026, so expect misses. Use it to try a username quickly on a computer where you cannot install anything.

#### Email addresses

- **[Epieos](https://epieos.com/)**: Public profiles tied to an email address or phone number. Use it to see whether an email address belongs to a real, active person.
- **[Hunter](https://hunter.io/)** (free account): A company's email pattern and published addresses. Use it to learn how a company writes its email addresses, so a fake one stands out.
- **[GHunt](https://github.com/mxrch/GHunt)**: What a Google account shows in public. Needs your own Google login. Use it to see whether a Gmail address has left public reviews on Google Maps.

#### Phone numbers

- **[Truecaller](https://www.truecaller.com/)** (free account): Crowd-sourced names and spam reports for phone numbers. Use it to see whether others have reported the number that keeps calling you.
- **[FreeCarrierLookup](https://freecarrierlookup.com/)**: Current carrier, and whether a line is mobile, landline or internet. Use it to tell an internet phone line from a real mobile number.
- **[NANPA](https://www.nanpa.com/)**: Which company was first assigned a US number block. Use it to learn which phone company to ask about a US number.

#### Posts and profiles

- **[Reddit](https://www.reddit.com/search/)**: Public posts and comments by an account. Use it to read what an account has said about a topic over the years.
- **[X advanced search](https://x.com/search-advanced)** (free account): Filters posts by words, account, date and engagement. Use it to find the first posts about an event, before the news had it.
- **[LinkedIn](https://www.linkedin.com/)** (free account): Work history, staff lists and company pages. People may see that you looked. Use it to check whether a recruiter really works where they say.
- **[Who Posted What](https://whopostedwhat.com/)**: Opens the search pages of many platforms with your keyword and date filled in. Use it to see what people posted about an event on the day it happened.

#### Channels and video

- **[TGStat](https://tgstat.com/)**: Finds Telegram channels, their growth and their most-shared posts. Use it to find where a rumor or a leak first spread on Telegram.
- **[Filmot](https://filmot.com/)**: Searches inside YouTube captions and transcripts. Use it to find the moment in a video when someone says a certain phrase.
- **[Telegram channel preview](https://t.me/s/telegram)**: Shows a public Telegram channel in the browser, with no account. Use it to read what a channel posts without joining it.
- **[YouTube Metadata](https://mattw.io/youtube-metadata/)**: Everything YouTube publishes about a video, channel or playlist. Use it to get the exact upload time of a video.

#### Ads and trends

- **[Meta Ad Library](https://www.facebook.com/ads/library/)**: Ads running on Facebook and Instagram, and the pages behind them. Use it to collect the ads behind a fake shop or a political campaign.
- **[Google Ads Transparency Center](https://adstransparency.google.com/)**: Ads a verified advertiser runs on Google and YouTube. Use it to see who paid for the ad that led to a fake shop.
- **[Brandwatch](https://www.brandwatch.com/)** (paid tool): Watches brands and topics across social media, forums and news. Use it to hear early that a false story about your company is spreading.
- **[Google Trends](https://trends.google.com/trends/)**: When and where people searched for something. Use it to see when interest in a rumor began, and in which country.

[Back to contents](#contents)

### Companies and money

Whether a company is real, who owns it, and where the money went.

#### Company registers

- **[SEC full-text search](https://www.sec.gov/edgar/search/)**: The full text of US company filings since 2001. Use it to find every filing that mentions a supplier, a product or a breach.
- **[UK Companies House](https://find-and-update.company-information.service.gov.uk/)**: The official UK register, with directors, owners and filings. Use it to see who directs a British company, and what else they run.
- **[OpenCorporates](https://opencorporates.com/)**: Company registers from around the world in one search. Use it to check that a company exists in the country it claims.
- **[GLEIF](https://search.gleif.org/)**: Official legal entity identifiers, with parent companies. Use it to learn which group a small subsidiary really belongs to.
- **[North Data](https://www.northdata.com/)**: European companies, with a map of who is connected to whom. Use it to see which other companies share a German firm's director.
- **[EU Business Registers](https://e-justice.europa.eu/topics/registers-business-insolvency-land/business-registers-search-company-eu_en)**: One search across the official registers of EU countries. Use it to find the official record of a company in an EU country you do not know.

#### Hidden owners

- **[ICIJ Offshore Leaks](https://offshoreleaks.icij.org/)**: Offshore companies from the Panama, Paradise and Pandora Papers. Being listed is not evidence of wrongdoing. Use it to look for an offshore company behind a property or a contract.
- **[OCCRP Aleph Pro](https://aleph.occrp.org/)** (free account): Records and leaks gathered by investigative reporters. You apply for access. Use it to search registries, court files and leaks from many countries together.
- **[Sayari](https://sayari.com/)** (paid tool): Ownership and trade links across countries, drawn as a network. Use it to trace a supplier back to an owner who is under sanctions.
- **[Moody's Orbis](https://www.moodys.com/web/en/us/capabilities/company-reference-data/orbis.html)** (paid tool): Financials and ownership for private companies worldwide. Use it to map a private group of companies across several countries.

#### Nonprofits and trade

- **[ProPublica Nonprofit Explorer](https://projects.propublica.org/nonprofits/)**: US nonprofit tax filings, including pay and grants. Use it to see what a charity pays its leaders before you donate.
- **[ImportYeti](https://www.importyeti.com/)**: US sea shipments, which show a company's suppliers. Use it to find the factory behind a US brand.
- **[Google Patents](https://patents.google.com/)**: Patents and applications from around the world, with inventors and owners. Use it to learn what a company is working on before it announces it.

#### Cryptocurrency

- **[Blockchair](https://blockchair.com/)**: Searches many blockchains at once. Use it to check the balance and history of the address in a ransom note.
- **[Arkham](https://arkm.com/)** (free account): Puts names to wallets and follows the flow of funds. Labels can be wrong. Use it to see which exchange received the stolen coins.
- **[mempool.space](https://mempool.space/)**: Bitcoin addresses and transactions. Use it to confirm that a Bitcoin payment was really made, and when.
- **[Etherscan](https://etherscan.io/)**: Ethereum addresses, tokens and contracts, with labels. Use it to see where the tokens went after a wallet was emptied.
- **[Chainalysis](https://www.chainalysis.com/)** (paid tool): Blockchain tracing used by police, banks and exchanges. Use it to follow a payment through many wallets in a case that may go to court.
- **[Chainabuse](https://www.chainabuse.com/)**: Scam reports sent in by victims. Use it to see whether other victims reported the same wallet.
- **[WalletExplorer](https://www.walletexplorer.com/)**: Groups Bitcoin addresses by wallet. Grouping is a guess. Use it to find a scammer's other addresses, and what they took in.

[Back to contents](#contents)

### Sanctions, courts and records

Official lists and records you can cite.

> Records mix up people who share a name. Never use them for decisions about jobs, credit or housing.

#### Sanctions

- **[OpenSanctions](https://www.opensanctions.org/)**: Sanctions and watchlists from many countries in one search. Use it to screen a new customer or supplier by name.
- **[OFAC sanctions search](https://sanctionssearch.ofac.treas.gov/)**: The official US list, with near matches and aliases. Use it to confirm a possible match against the official US record.
- **[LSEG World-Check](https://www.lseg.com/en/risk-intelligence/screening-solutions/world-check-kyc-screening)** (paid tool): Screening for sanctions, political exposure and bad press. Use it to screen thousands of customers the way banks do.
- **[UK sanctions list](https://www.gov.uk/government/publications/the-uk-sanctions-list)**: The official UK list of people, companies and ships. Use it to check a supplier before a British company pays them.
- **[EU sanctions map](https://www.sanctionsmap.eu/)**: EU sanctions by country, with the people and companies they name. Use it to see which EU rules apply to a country you trade with.

#### Courts

- **[CourtListener](https://www.courtlistener.com/)**: US federal filings and opinions, including documents shared from PACER. Use it to find lawsuits and bankruptcies before you sign a contract.
- **[judyrecords](https://www.judyrecords.com/)**: Hundreds of millions of US court cases, including state and county. Use it to look for a state or county case that federal sites do not show.
- **[PACER](https://pacer.uscourts.gov/)** (paid tool): Every US federal court filing. Use it to get every document in a federal case, not only the ones others shared.

#### Government records

- **[USAspending](https://www.usaspending.gov/)**: US government contracts and grants. Use it to see which agencies paid a contractor, and for what.
- **[DocumentCloud](https://www.documentcloud.org/)**: Source documents published by newsrooms. Use it to read the original document behind a news story.
- **[FEC data](https://www.fec.gov/data/)**: US political donations. Using donor lists to sell or solicit is illegal. Use it to see which campaigns a company's executives gave to.
- **[NETR Online](https://publicrecords.netronline.com/)**: Finds the right US county office for property and deed records. Use it to find out who owns a building, starting from its county.

#### Records about people

- **[FamilySearch](https://www.familysearch.org/)** (free account): Birth, marriage, death and census records from around the world. Use it to look for the family of someone who died with no known heirs.
- **[LexisNexis Accurint](https://lexisnexisrisk.com/en-us/law-enforcement-public-safety/products/accurint-for-law-enforcement)** (paid tool): Address history, assets and associates. For vetted professionals with a permitted purpose. Use it to confirm a person's past addresses in a licensed investigation.
- **[NamUs](https://namus.nij.ojp.gov/)**: US records of missing and unidentified people. Use it to look for a match between a missing person and an unidentified one.
- **[Interpol notices](https://www.interpol.int/How-we-work/Notices/Red-Notices/View-Red-Notices)**: Public notices for people wanted by police around the world. Use it to check whether a name in a report belongs to someone wanted abroad.
- **[FINRA BrokerCheck](https://brokercheck.finra.org/)**: US brokers and advisers: jobs, licenses and complaints. Use it to check a financial adviser's license before you hand over your savings.
- **[Federal inmate locator](https://www.bop.gov/inmateloc/)**: US federal prisoners since 1982. Match the date of birth, not just the name. Use it to confirm whether someone in a fraud case is in federal prison.
- **[NSOPW](https://www.nsopw.gov/)**: Official US sex offender registry. Misusing it to harass is a crime. Use it to check an accusation from social media against the official record.

[Back to contents](#contents)

### Photos, video and documents

Where a file came from, and whether it is what it claims to be.

> Face-search sites are left out on purpose. They identify strangers without consent and are often wrong. Uploading a file can make it public, so never upload confidential material.

#### Find the original

- **[Google Images](https://images.google.com/)**: Matching and similar pictures, and text inside them. Use it to find where a product or profile photo was copied from.
- **[TinEye](https://tineye.com/)**: Finds the oldest known copy of a picture. Use it to show that a photo of today's news is years old.
- **[Yandex Images](https://yandex.com/images/)**: Strong at matching places and objects. Do not use it to identify people. Use it to match a building or street scene that other engines miss.

#### Check whether it is real

- **[ExifTool](https://exiftool.org/)**: Reads hidden data in photos, video and documents on your own computer, the safest way. Use it to check when and where a photo was taken before you trust it.
- **[InVID-WeVerify](https://www.invid-project.eu/tools-and-services/invid-verification-plugin/)**: Browser add-on that splits a video into frames you can search. Use it to search a viral clip frame by frame for its first upload.
- **[Forensically](https://29a.ch/photo-forensics/)**: Looks for signs of editing, inside your own browser. Use it to spot a part of a photo that was copied or painted over.
- **[Content Credentials](https://verify.contentauthenticity.org/)**: Shows who made or edited a file, if it was signed. Use it to check whether a news photo still carries its maker's signature.
- **[ImageWhisperer](https://imagewhisperer.org/)** (free account): Judges whether a picture was made by AI, and says why. Use it to get a second opinion on a profile photo that looks too perfect.

#### Read documents

- **[Google Pinpoint](https://journaliststudio.google.com/pinpoint/about)** (free account): Makes thousands of documents, images and recordings searchable. Use it to search a thousand scanned pages for one name.
- **[Dangerzone](https://dangerzone.rocks/)**: Turns a risky document into a safe PDF on your own computer. Use it to read an attachment from a stranger without risking your computer.

[Back to contents](#contents)

### Places and transport

Where something happened, what the place looked like, and what passed through.

#### Satellite images

- **[Google Earth](https://earth.google.com/web/)**: Satellite images and 3D terrain, with past years to compare. Use it to see what a place looked like before and after a claimed event.
- **[Copernicus Browser](https://browser.dataspace.copernicus.eu/)**: Dated Sentinel images of any place, every few days. Use it to look for smoke, floods or burned ground on an exact date.
- **[Esri Wayback](https://livingatlas.arcgis.com/wayback/)**: Older versions of a world satellite map, to see what changed. Use it to find the year a building appeared.
- **[NASA Worldview](https://worldview.earthdata.nasa.gov/)**: Daily images of the whole planet since 2000. Use it to see where wildfire smoke or a storm was on a given day.
- **[USGS EarthExplorer](https://earthexplorer.usgs.gov/)** (free account): Landsat images back to 1972, and old aerial photos. Use it to follow how a coast, a mine or a city changed since the 1970s.
- **[Planet](https://www.planet.com/)** (paid tool): Near-daily images of most places, in high detail. Use it to watch a construction site or a border crossing day by day.

#### Maps and street level

- **[Google Maps](https://www.google.com/maps)**: Maps, businesses and dated street photos. Use it to match a shop sign or a road layout to a photo.
- **[Overpass Turbo](https://overpass-turbo.eu/)**: Finds every mapped place that matches a description you write as a query. Use it to find every bridge in a region that has a church and a railway beside it.
- **[Bellingcat OpenStreetMap search](https://osm-search.bellingcat.com/)** (free account): Finds spots where certain features sit close together, with no code to write. Use it to find a spot by listing three things you can see in a photo of it.
- **[Mapillary](https://www.mapillary.com/app/)**: Dated street photos from volunteers. Use it to see a street that Google has not photographed lately.

#### Location and time clues

- **[SunCalc](https://www.suncalc.org/)**: Sun position and shadow length for any place and time. Use it to test whether the shadows in a photo fit the time it claims.
- **[WiGLE](https://wigle.net/)** (free account): Where Wi-Fi networks were seen. Do not use it to find a person's home. Use it to find which city the network name in a screenshot points to.
- **[Open-Meteo history](https://open-meteo.com/en/docs/historical-weather-api)**: Weather at a place on a past date. Use it to test whether it really rained on the day a video claims.
- **[Plonk It](https://www.plonkit.net/guide)**: Road, sign and pole clues for each country. Use it to guess the country in a photo from its road lines, poles and signs.

#### Conflict and breaking events

- **[ACLED](https://acleddata.com/)** (free account): Conflict and protest events, coded by researchers. Use it to chart how violence in a region changed over the years.
- **[Liveuamap](https://liveuamap.com/)**: Conflict reports on a live map. Use it to see what was reported near a place in the last few hours.
- **[Dataminr](https://www.dataminr.com/)** (paid tool): Early alerts on breaking events from public signals. Use it to learn about an incident near your offices before the news has it.

#### Aircraft

- **[ADS-B Exchange](https://globe.adsbexchange.com/)**: Live and past flights, without hiding aircraft on request. Use it to see where a company jet or a military plane has been.
- **[Flightradar24](https://www.flightradar24.com/)**: Live flights, with recent history for each aircraft. Use it to check whether a passenger flight landed when someone says it did.
- **[FAA registry](https://registry.faa.gov/aircraftinquiry/)**: The official US aircraft register. Use it to find the registered owner of an American plane.
- **[OpenSky Network](https://opensky-network.org/)**: Live flights from volunteer receivers. Researchers can apply for years of past data. Use it to check a flight against a second, independent source.

#### Ships

- **[MarineTraffic](https://www.marinetraffic.com/)**: Live ship positions and port calls. Use it to see which ships are near a port or a damaged cable.
- **[Global Fishing Watch](https://globalfishingwatch.org/map)**: Fishing activity on a world map, including ships that switch off their signal. Use it to spot a ship that went silent near a protected area.
- **[Equasis](https://www.equasis.org/)** (free account): Ship owners, managers and inspections. Use it to find the company that manages a ship, and the ship's inspection record.
- **[Lloyd's List Intelligence](https://www.lloydslistintelligence.com/)** (paid tool): Ship movements, ownership and sanctions risk. Use it to check a ship's past before you charter or insure it.

#### Cars and trucks

- **[NHTSA VIN decoder](https://vpic.nhtsa.dot.gov/decoder/)**: Official US details: make, model, year and factory. Use it to check that a VIN matches the car in front of you.
- **[CARFAX](https://www.carfax.com/)** (paid tool): Accident, service and ownership history. Use it to learn about a used car's accidents and past owners before you buy it.
- **[NICB VINCheck](https://www.nicb.org/vincheck)**: US theft and total-loss records. Use it to find out whether a used car was stolen or written off.

[Back to contents](#contents)

### Search, capture and casework

The everyday kit: search well, save proof, connect facts and stay safe.

#### Search deeper

- **[Google Hacking Database](https://www.exploit-db.com/google-hacking-database)**: Ready-made searches that surface exposed files and pages. Use it to check whether your own company left files or login pages open to search.
- **[GitHub code search](https://github.com/search)** (free account): Public code that mentions a domain, name or key. Use it to find passwords or keys that your developers published by mistake.
- **[Google Advanced Search](https://www.google.com/advanced_search)**: Exact words, one site, file type or date, without learning the operators. Use it to find every PDF on one site that mentions a name.
- **[grep.app](https://grep.app/)**: Fast search across public code, no account needed. Use it to find public code that mentions your company's domain.

#### News and fact-checks

- **[GDELT](https://www.gdeltproject.org/)**: News coverage from almost every country, as data. Use it to compare how the press in different countries covers one event.
- **[Internet Archive TV News](https://archive.org/details/tv)**: Searches US television captions and plays the clip. Use it to find the clip behind a quote that is going around.
- **[Google Fact Check Explorer](https://toolbox.google.com/factcheck/explorer)**: Searches published fact-checks. Use it to see whether a viral claim has already been checked.
- **[Factiva](https://www.dowjones.com/business-intelligence/factiva/)** (paid tool): Licensed news and company archives from around the world. Use it to search decades of press coverage about a company.
- **[Google News](https://news.google.com/)**: Current headlines by topic, place or source. Use it to follow a developing story through local newspapers.
- **[EUvsDisinfo](https://euvsdisinfo.eu/disinformation-cases/)**: A database of pro-Kremlin disinformation cases. Use it to recognize a story that has been used as propaganda before.

#### Save evidence

- **[Save Page Now](https://web.archive.org/save)**: Makes a dated, public copy in the Wayback Machine. Use it to keep proof of a post before it disappears.
- **[ArchiveWeb.page](https://archiveweb.page/)**: Records pages exactly as you browse them, on your own computer. Use it to save a page that only shows after you scroll or log in.
- **[Hunchly](https://hunch.ly/)** (paid tool): Saves every page you visit in a case, so nothing is lost. Use it to show a court how you found each page, and when.
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**: Downloads video and its details from most sites. Runs on your computer. Use it to keep a copy of a video before it is taken down.
- **[Auto Archiver](https://auto-archiver.readthedocs.io/)**: Archives long lists of posts, videos and pages. Built by Bellingcat. Use it to save hundreds of posts from a spreadsheet in one run.

#### Automate and connect

- **[SpiderFoot](https://github.com/smicallef/spiderfoot)**: Runs over 200 checks on one target and links the results. Runs on your computer. Use it to get a first picture of everything tied to a domain.
- **[Maltego](https://www.maltego.com/)** (free account): Draws links between people, domains and companies, pulling in data as you go. Use it to map how the people, sites and companies in a case connect.
- **[theHarvester](https://github.com/laramies/theHarvester)**: Collects emails, subdomains and hosts from public sources. Runs on your computer. Use it to see which of your company's email addresses are easy to find.
- **[i2 Analyst's Notebook](https://i2group.com/solutions/i2-analysts-notebook)** (paid tool): Link charts and timelines, common in police work. Use it to show a court how calls, payments and people connect.
- **[ShadowDragon](https://shadowdragon.io/)** (paid tool): Searches social and public sources together, for investigators. Use it to follow a fraud ring across many platforms at once.
- **[Obsidian](https://obsidian.md/)**: Notes on your own computer, kept as plain text files. Use it to link your notes on the people, places and dates in one case.

#### Protect yourself

- **[Tor Browser](https://www.torproject.org/download/)**: Hides your address from the sites you visit, and opens onion sites. Use it to look at a suspect's site without showing your own address.
- **[Authentic8 Silo](https://www.authentic8.com/)** (paid tool): A disposable cloud browser that hides who and where you are. Use it to open a hostile site without risk to your own computer.
- **[Tails](https://tails.net/)**: A private operating system on a USB stick that forgets everything when you shut it down. Use it to work on a borrowed computer without leaving traces on it.
- **[Trace Labs OSINT VM](https://www.tracelabs.org/initiatives/osint-vm)**: A virtual machine with OSINT tools ready to use. Use it to start each case on a clean research computer.

[Back to contents](#contents)

## Threat intelligence

Find out who is attacking, how they work, and what to do about it.

### Indicators

Check an address, link, file hash or email before you act on it.

> Treat live links and files as dangerous. Look up a hash instead of uploading the file, and write links as hxxp://example[.]com so nobody clicks them.

#### All-in-one lookups

- **[VirusTotal](https://www.virustotal.com/)**: Verdicts from dozens of security engines, with related files and domains. Uploads are shared. Use it to decide in a minute whether an alert deserves more of your time.
- **[LevelBlue OTX](https://otx.alienvault.com/)** (free account): Community reports that mention your indicator. Formerly AlienVault OTX. Use it to see which campaign an address from your logs was linked to.
- **[Pulsedive](https://pulsedive.com/)** (free account): Risk, registration and linked threats for an indicator. Use it to find other domains linked to the one in your alert.
- **[Google Threat Intelligence](https://cloud.google.com/security/products/threat-intelligence)** (paid tool): VirusTotal's full data joined with Mandiant's research on attackers. Use it to learn which group uses the malware you just found.
- **[Recorded Future](https://www.recordedfuture.com/)** (paid tool): Risk scores and context from technical, open and dark web sources. Use it to rank a long list of indicators by risk.
- **[Cisco Talos](https://talosintelligence.com/)**: Reputation and email volume for an address or domain. Use it to see whether an address suddenly sends far more email than usual.

#### IP reputation

- **[GreyNoise](https://viz.greynoise.io/)**: Tells mass scanning apart from attacks aimed at you. Use it to clear the alerts about scanners that hit everyone.
- **[AbuseIPDB](https://www.abuseipdb.com/)**: Attack reports from other defenders. Use it to check an address that keeps failing to log in.
- **[CrowdSec](https://app.crowdsec.net/cti)**: What an address was seen attacking, from a shared network of sensors. Use it to tell whether an address guesses passwords or scans websites.
- **[SANS Internet Storm Center](https://isc.sans.edu/)**: Attack reports from sensors worldwide, and a daily diary. Use it to check whether others see the same odd traffic today.
- **[Spamhaus](https://check.spamhaus.org/)**: A widely used blocklist, with the reason for each entry. Use it to find out why other mail servers refuse yours, and how to get off the list.

#### Links and phishing

- **[urlscan.io](https://urlscan.io/)**: Screenshots and past scans of a page. New scans are public unless you change that. Use it to see what the link in a suspicious text message really opens.
- **[URLhaus](https://urlhaus.abuse.ch/browse/)**: Links that are spreading malware now. Use it to check whether a download link is known to deliver malware.
- **[dnstwist](https://dnstwist.it/)**: Finds registered look-alikes of a domain. Use it to find fake versions of your domain before your customers do.
- **[Cloudflare URL Scanner](https://radar.cloudflare.com/scan)**: Opens a link for you and reports what it loaded. Use it to see which other sites a suspicious page pulls its code from.
- **[PhishTank](https://phishtank.org/)**: Phishing sites reported and voted on by volunteers. Use it to see whether others have confirmed that a page is phishing.

#### Suspicious email

- **[Sublime EML Analyzer](https://analyzer.sublime.security/)**: Runs a saved email through detection rules and says what looks wrong. Use it to show a colleague why an email is phishing.
- **[Google Messageheader](https://toolbox.googleapps.com/apps/messageheader/)**: Shows the path an email took, from its headers. Use it to see which server an email really came from.

[Back to contents](#contents)

### Attacker infrastructure

From one address or domain to everything else the same people run.

#### Internet scanners

- **[Shodan](https://www.shodan.io/)** (free account): Open services, banners and known flaws on any address. Use it to see what your own network shows to the internet.
- **[Censys](https://platform.censys.io/)** (free account): A second, independent scan, strong on certificates and history. Use it to find other servers that use the same certificate as a known bad one.
- **[FOFA](https://en.fofa.info/)** (free account): A scanner from China, with its own coverage and device fingerprints. Use it to find more servers that show the same fake login page.
- **[ZoomEye](https://www.zoomeye.ai/)** (free account): Another independent scan, searchable by device and service. Use it to find servers that the other scanners missed.
- **[Netlas](https://app.netlas.io/)** (free account): Scan results joined with DNS and domain registration data. Use it to find servers that name your company in a certificate or a page title.

#### Passive DNS and command servers

- **[Validin](https://www.validin.com/)** (free account): DNS history, certificates and page content, built for pivoting. Use it to go from one phishing domain to the rest of the campaign.
- **[Silent Push](https://www.silentpush.com/)** (free account): DNS and web data for finding attacker sites early. Use it to find attacker domains that are set up but not yet in use.
- **[Hunt.io](https://hunt.io/)** (paid tool): Tracks live command servers and open attacker folders. Use it to see the files an attacker left on an open server.
- **[ThreatFox](https://threatfox.abuse.ch/browse/)**: Indicators by malware family, including command servers. Use it to block what one malware family is using this week.
- **[C2IntelFeeds](https://github.com/drb-ra/C2IntelFeeds)**: Lists of live command servers, found by internet scans. Use it to raise an alert when a computer in your network contacts a known command server.

[Back to contents](#contents)

### Malware

Find out what a file does without running it on your own machine.

> Uploads can become public. Look up the hash first, and never upload a file that holds private data.

#### Sandboxes

- **[Triage](https://tria.ge/)** (free account): Runs files and links, then pulls out the malware's own settings. Use it to get the command server's address out of a malware sample.
- **[Hybrid Analysis](https://hybrid-analysis.com/)**: Behavior reports on files and links, searchable by hash. Use it to see what an email attachment would have done.
- **[ANY.RUN](https://any.run/)** (free account): Lets you click inside the sandbox while the sample runs. Use it to click through a fake installer to see what happens next.
- **[Joe Sandbox](https://www.joesandbox.com/)** (free account): Very detailed reports for Windows, macOS and Linux files. Use it to get a report detailed enough to write detections from.
- **[VMRay](https://www.vmray.com/)** (paid tool): A sandbox built to stay hidden from malware that checks for one. Use it to test a sample that stays quiet in other sandboxes.
- **[Filescan.io](https://www.filescan.io/)**: Fast checks by emulation, for a first look. Use it to get a first verdict while a full sandbox is still running.

#### Samples and families

- **[Malpedia](https://malpedia.caad.fkie.fraunhofer.de/)**: Malware families, with the reports that describe them. Use it to learn what other vendors call a malware family.
- **[MalwareBazaar](https://bazaar.abuse.ch/browse/)**: Malware samples to search by hash, family or tag. Use it to get a fresh sample of a family to study in your lab.

#### Take a file apart

- **[Ghidra](https://github.com/NationalSecurityAgency/ghidra)**: The NSA's reverse engineering suite, open to everyone. Use it to find out how a program hides, or how it talks to its server.
- **[capa](https://github.com/mandiant/capa)**: Says in plain terms what a program is able to do. Use it to decide whether an unknown program is worth taking apart.
- **[IDA Free](https://hex-rays.com/ida-free)** (free account): The free edition of the best-known disassembler and decompiler, for Intel and AMD programs. Use it to read a suspicious Windows program function by function.
- **[REMnux](https://remnux.org/)**: A Linux system with malware analysis tools ready to use. Use it to set up a safe analysis lab in an afternoon.
- **[FLARE-VM](https://github.com/mandiant/flare-vm)**: Turns a Windows virtual machine into a malware lab. Use it to take malware apart with Windows tools that are already installed.
- **[Detect It Easy](https://github.com/horsicq/Detect-It-Easy)**: Identifies a file's type, compiler and packer. Use it to see whether a program is packed before you open it in Ghidra.

[Back to contents](#contents)

### Actors and reports

Who the groups are, what they did, and what others have written.

#### Actor profiles

- **[MITRE ATT&CK Groups](https://attack.mitre.org/groups/)**: Known groups, with the techniques and software each one uses. Use it to list the techniques of a group that targets your industry.
- **[ETDA Threat Group Cards](https://apt.etda.or.th/cgi-bin/aptgroups.cgi)**: Profiles of groups, with their other names, targets and operations. Use it to find out that two reports describe the same group.
- **[MISP Galaxy](https://misp-galaxy.org/)**: Linked lists of actors, tools and targets that other platforms can load. Use it to get every alias of a group in a form that software can read.
- **[Microsoft threat actor names](https://learn.microsoft.com/en-us/defender-xdr/microsoft-threat-actor-naming)**: Which weather name matches which other name. Use it to translate a name like Midnight Blizzard into the one your report uses.

#### Reports

- **[ORKL](https://orkl.eu/)**: A searchable library of public threat reports. Use it to find every public report that mentions a tool or a group.
- **[The DFIR Report](https://thedfirreport.com/)**: Real intrusions told step by step, with detections. Use it to learn what an intrusion looks like, from first click to ransom note.
- **[CISA advisories](https://www.cisa.gov/news-events/cybersecurity-advisories)**: Official US alerts, with techniques and indicators. Use it to turn an official warning into checks for your own network.
- **[Unit 42](https://unit42.paloaltonetworks.com/)**: Palo Alto Networks' research on campaigns and malware. Use it to read a full study of one campaign, with indicators to search for.
- **[Google threat intelligence blog](https://cloud.google.com/blog/topics/threat-intelligence)**: Mandiant and Google research on groups and their tools. Use it to learn how a newly named group breaks in.

#### Security news

- **[Feedly Threat Intelligence](https://feedly.com/)** (paid tool): Gathers reports and pulls out actors, malware and indicators. Use it to follow hundreds of sources without reading them all.
- **[BleepingComputer](https://www.bleepingcomputer.com/)**: Fast daily coverage of attacks and flaws. Use it to hear about a new attack or flaw the day it happens.
- **[The Record](https://therecord.media/)**: News reporting on cybercrime, governments and policy. Use it to follow the arrests and the politics behind an attack.

[Back to contents](#contents)

### Ransomware, leaks and the dark web

Who claims to have been hit, what has leaked, and where it is sold.

> Claims by criminals can be lies. Never download leaked data, and never log in with a leaked password.

#### Ransomware

- **[Ransomware.live](https://www.ransomware.live/)**: Live victim claims, group profiles, ransom notes and negotiations. Use it to check whether a supplier has appeared on a leak site.
- **[RansomLook](https://www.ransomlook.io/)**: Watches ransomware leak sites and markets, with an open API. Use it to confirm a claim you saw on another tracker.
- **[ID Ransomware](https://id-ransomware.malwarehunterteam.com/)**: Names the ransomware from a note or a locked file. Use it to know what you are dealing with before you call the police or your insurer.
- **[No More Ransom](https://www.nomoreransom.org/)**: Unlocking tools from police and security firms. Use it to unlock files without paying, if a tool exists for that ransomware.

#### Breaches and leaked logins

- **[Have I Been Pwned](https://haveibeenpwned.com/)**: Which breaches include an email address, and whether a password has leaked. Use it to find out which breach exposed an address, and what was taken.
- **[Hudson Rock](https://www.hudsonrock.com/free-tools)**: Whether a company's staff or customers were infected by password-stealing malware. Use it to find out whether an infected home computer leaked company logins.
- **[Intelligence X](https://intelx.io/)** (free account): Searches leaks, pastes and the dark web. Results can hold stolen data, so read and do not keep. Use it to see whether your domain appears in a leak or a paste.
- **[SpyCloud](https://spycloud.com/)** (paid tool): Stolen logins and malware infections tied to your organization. Use it to reset stolen logins before someone uses them.
- **[Flare](https://flare.io/)** (paid tool): Watches dark web markets, chat channels and code for your company's name. Use it to hear that a secret key of yours was posted in public code.

#### Dark web

- **[Flashpoint](https://flashpoint.io/)** (paid tool): Forum, market and chat monitoring, with analysts behind it. Use it to learn when access to your company is offered for sale.
- **[DarkOwl](https://www.darkowl.com/)** (paid tool): A large, searchable copy of dark web pages. Use it to look for your company's name on the dark web without going there.
- **[deepdarkCTI](https://github.com/fastfire/deepdarkCTI)**: A maintained list of dark web and Telegram sources. Use it to find the forum or channel where a group posts.
- **[Ahmia](https://ahmia.fi/)**: Search engine for onion sites. Use it to see whether onion sites mention your brand.

[Back to contents](#contents)

### Vulnerabilities and exploits

Which flaws matter today, and why.

#### What to patch first

- **[CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)**: Flaws confirmed as exploited, with US government patch dates. Use it to choose which of 500 open flaws to fix this week.
- **[VulnCheck](https://www.vulncheck.com/)** (free account): A wider list of exploited flaws, with proof. Use it to catch flaws that are being exploited but are not on CISA's list.
- **[ramen-cve](https://github.com/cesiumskater/CTI-CTH-Ramen-Budget)**: Full CVE pipeline: STIX, Sigma, YARA and scheduling. Runs on your computer. Use it to sort a scanner report and get detection rules for the worst of it.
- **[EPSS](https://www.first.org/epss/)**: How likely a flaw is to be exploited soon. Use it to decide between two flaws with the same severity score.

#### Details about a flaw

- **[NVD](https://nvd.nist.gov/)**: Affected products and references from NIST. Since April 2026 it fills them in for priority flaws only. Use it to look up which versions of a product are affected.
- **[CVE.org](https://www.cve.org/)**: The official record, from whoever assigned the number. Use it to read what the vendor itself says about a flaw.
- **[EU Vulnerability Database](https://euvd.enisa.europa.eu/)**: ENISA's own catalog, with exploited and critical lists. Use it to check a flaw against Europe's own list of exploited ones.
- **[OSV](https://osv.dev/)**: Flaws in open-source packages, by exact version. Use it to check whether a library in your project has a known flaw.

#### Exploits

- **[Exploit-DB](https://www.exploit-db.com/)**: An archive of public exploits and proof-of-concept code. Use it to see whether ready-made attack code exists for a flaw.
- **[Rapid7 database](https://www.rapid7.com/db/)**: Known flaws, with the Metasploit module for each one that has one. Use it to see whether even an unskilled attacker could use a flaw.

[Back to contents](#contents)

### Platforms and sharing

Store what you learn, get it from others, and pass it on.

#### Threat intelligence platforms

- **[MISP](https://www.misp-project.org/)**: Store, link and share indicators with other organizations. You host it. Use it to share indicators with partners without emailing spreadsheets.
- **[OpenCTI](https://filigran.io/products/opencti)**: Links actors, campaigns and indicators in one knowledge base. You host it. Use it to show how one campaign connects actors, malware and victims.
- **[Anomali](https://www.anomali.com/)** (paid tool): Commercial platform that matches intelligence against your own logs. Use it to learn that an address in last month's logs has turned out to be hostile.
- **[IntelOwl](https://intelowlproject.github.io/)**: Sends one indicator to many services at once. You host it. Use it to save yourself from opening twenty tabs for one alert.

#### Free feeds

- **[abuse.ch](https://abuse.ch/)** (free account): Feeds of malware links, samples and command servers. Use it to block known malware sites at your own firewall.
- **[Emerging Threats Open](https://rules.emergingthreats.net/open/)**: Network detection rules and address lists. Use it to give a new Suricata sensor its first set of rules.
- **[FireHOL IP Lists](https://iplists.firehol.org/)**: Tracks hundreds of public blocklists: size, age, changes and overlap. Use it to judge a blocklist before you trust it on your firewall.

#### Sharing and standards

- **[National Council of ISACs](https://www.nationalisacs.org/)**: Finds the sharing group for your industry. Use it to find the group that warns hospitals, banks or utilities like yours.
- **[CISA Automated Indicator Sharing](https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/automated-indicator-sharing-ais)** (free account): Machine-to-machine sharing run by the US government. You sign an agreement to join. Use it to receive indicators from the US government as they come in.
- **[STIX and TAXII](https://oasis-open.github.io/cti-documentation/)**: The standard format for intelligence, and the standard way to send it. Use it to connect two platforms so that they pass each other indicators.
- **[Traffic Light Protocol](https://www.first.org/tlp/)**: What each color lets you share, and with whom. Use it to know whether you may forward a report marked amber.

[Back to contents](#contents)

## Threat hunting

Look for attackers who are already inside your own systems.

### Behavior and hunt ideas

What attackers do, and where to start looking.

#### Attacker behavior

- **[MITRE ATT&CK](https://attack.mitre.org/)**: Known attacker techniques, with how to detect them and who uses them. Use it to name what you saw in words every other analyst knows.
- **[ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/)**: Color in the ATT&CK matrix to show coverage or compare groups. Use it to show a manager which techniques you cannot detect yet.
- **[MITRE D3FEND](https://d3fend.mitre.org/)**: Defenses, matched to the techniques they counter. Use it to find a defense against a technique you cannot block today.
- **[CTID Mappings Explorer](https://ctid.mitre.org/mappings)**: Links ATT&CK techniques to security controls and cloud features. Use it to show an auditor which attacks a NIST control covers.

#### Hunt ideas

- **[HEARTH](https://hearth.thorcollective.com/)**: Hundreds of hunt ideas from the community, ready to borrow. Use it to pick your next hunt when you have an hour and no idea.
- **[Threat Hunter Playbook](https://threathunterplaybook.com/)**: Full hunts, from the idea to working queries. Use it to watch how an experienced hunter works through a question.
- **[DeTT&CT](https://github.com/rabobank-cdc/DeTTECT)**: Scores what your logs let you see against ATT&CK. Use it to find the techniques that your logs could never show.

#### Abused built-in tools

- **[LOLBAS](https://lolbas-project.github.io/)**: Windows programs that attackers misuse, with example commands. Use it to check whether a Windows program in an alert is being misused.
- **[GTFOBins](https://gtfobins.org/)**: The same idea for Linux and Unix. Use it to see why an ordinary Linux command in your logs may not be harmless.
- **[LOLDrivers](https://www.loldrivers.io/)**: Vulnerable and malicious Windows drivers, with hashes. Use it to check whether a driver on your network is known to be abused.
- **[LOLRMM](https://lolrmm.io/)**: Remote support tools that intruders install to stay in. Use it to spot an AnyDesk or TeamViewer that your IT team never installed.

[Back to contents](#contents)

### Detection rules and queries

Ready-made searches, and tools to write your own.

#### Rule libraries

- **[Sigma rules](https://github.com/SigmaHQ/sigma)**: Thousands of detection rules that work with most log systems. Use it to start from a tested rule instead of a blank page.
- **[Elastic detection rules](https://github.com/elastic/detection-rules)**: Elastic's own rules, with notes on how to investigate each one. Use it to learn how to investigate an alert, not only how to raise one.
- **[Splunk Security Content](https://research.splunk.com/)**: Splunk's searches, grouped into stories about real attacks. Use it to load searches for a threat that is in the news.
- **[Microsoft Sentinel content](https://github.com/Azure/Azure-Sentinel)**: Detections and hunting queries from Microsoft and the community. Use it to find a ready query for Microsoft 365 or Azure logs.
- **[SOC Prime](https://socprime.com/)** (paid tool): A large market of rules, translated for your system. Use it to find a ready rule for a threat that was reported this week.
- **[KQL Search](https://www.kqlsearch.com/)**: Finds shared queries for Sentinel and Defender. Use it to start a hunt in Defender from somebody else's working query.
- **[YARA Forge](https://yarahq.github.io/)**: One tested bundle of public YARA rules. Use it to scan a folder of suspicious files with rules others have tested.

#### Write and convert rules

- **[Detection Studio](https://detection.studio/)**: Write Sigma rules in the browser and convert them for most log systems. Use it to turn one Sigma rule into a query for your own system.
- **[Uncoder IO](https://github.com/UncoderIO/Uncoder_IO)**: Translates rules between query languages. Runs on your computer. Use it to take your rules with you when you change log systems.
- **[regex101](https://regex101.com/)**: Tests and explains regular expressions. Paste nothing private. Use it to test a pattern on sample log lines before you put it in a rule.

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
- **[Sysmon Modular](https://github.com/olafhartong/sysmon-modular)**: Ready-made Sysmon settings, matched to ATT&CK. Use it to start Sysmon with settings that others have already tuned.
- **[Windows Security Log Encyclopedia](https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/)**: What each Windows event number means. Use it to look up what event 4625 means, and which fields matter.

#### Accounts and Microsoft 365

- **[BloodHound Community Edition](https://github.com/SpecterOps/BloodHound)**: Draws the paths from an ordinary account to full control. Use it to find the one permission that would hand an intruder everything.
- **[Microsoft Extractor Suite](https://github.com/invictus-ir/Microsoft-Extractor-Suite)**: Collects Microsoft 365 and Entra logs for an investigation. Use it to see what an intruder did in a stolen mailbox.
- **[ScubaGear](https://github.com/cisagov/ScubaGear)**: Checks Microsoft 365 settings against CISA's baselines. Use it to find weak Microsoft 365 settings before an intruder does.

#### Cloud accounts

- **[Prowler](https://github.com/prowler-cloud/prowler)**: Checks AWS, Azure and Google Cloud for risky settings. Use it to find a storage bucket that anyone on the internet can open.
- **[TrailDiscover](https://traildiscover.cloud/)**: Which AWS events attackers have really used, and what they mean. Use it to decide which AWS events deserve an alert.

[Back to contents](#contents)

### Endpoints and networks

What happened on a computer, and what crossed the wire.

#### Live computers

- **[Velociraptor](https://docs.velociraptor.app/)**: Hunts across thousands of computers and collects evidence. Use it to ask 500 computers whether one file exists on any of them.
- **[osquery](https://osquery.io/)**: Ask a computer about itself in SQL. Use it to list every program that starts by itself across your machines.
- **[CrowdStrike Falcon](https://www.crowdstrike.com/en-us/platform/endpoint-security/)** (paid tool): Endpoint protection with searchable activity records. Use it to trace an alert back to the process that started it.
- **[Microsoft Defender](https://www.microsoft.com/en-us/security/microsoft-defender-suite)** (paid tool): Endpoint, email and identity activity, searched in KQL. Use it to hunt across computers, mailboxes and accounts with one query.
- **[SentinelOne](https://www.sentinelone.com/)** (paid tool): Endpoint protection that ties events into one story. Use it to see the whole chain of events behind one alert.
- **[Sysinternals](https://learn.microsoft.com/en-us/sysinternals/)**: Microsoft's own tools for looking inside Windows. Use it to see what a strange process is doing on one computer right now.
- **[THOR Lite](https://www.nextron-systems.com/thor-lite/)** (free account): Scans a computer for known attacker files and traces. You request a free license first. Use it to scan a computer that you think was broken into.

#### Disk and memory forensics

- **[Eric Zimmerman's tools](https://ericzimmerman.github.io/)**: Reads the traces Windows keeps of programs, files and folders. Use it to show which programs ran on a computer, and when.
- **[Volatility 3](https://github.com/volatilityfoundation/volatility3)**: Finds processes, connections and hidden code in a memory image. Use it to find malware that never touched the disk.
- **[Autopsy](https://www.autopsy.com/)**: Examines a disk image in a normal window. Use it to recover deleted files from a copy of a drive.
- **[KAPE](https://www.kroll.com/en/services/cyber/incident-response-recovery/kroll-artifact-parser-and-extractor-kape)**: Collects and reads key Windows evidence in minutes. Check its license before client work. Use it to collect the key evidence before a computer is wiped.
- **[Magnet Axiom](https://www.magnetforensics.com/products/magnet-axiom/)** (paid tool): Computers, phones and cloud accounts in one case. Use it to show how a file moved from someone's phone to their laptop.
- **[Timesketch](https://timesketch.org/)**: Lets a team work through one shared timeline. Use it to let three analysts mark up the same incident at once.
- **[UAC](https://github.com/tclahr/uac)**: Collects evidence from Linux, macOS and other Unix systems. Use it to save what a hacked Linux server knows before you restart it.

#### Network traffic

- **[Wireshark](https://www.wireshark.org/)**: Reads captured traffic packet by packet. Use it to see exactly what a device sent, and to whom.
- **[Zeek](https://zeek.org/)**: Turns traffic into clear logs of every connection. Use it to keep a searchable record of every connection without storing all the traffic.
- **[Suricata](https://suricata.io/)**: Matches traffic against rules, and can block it. Use it to raise an alert when known bad traffic crosses your network.
- **[NetworkMiner](https://www.netresec.com/?page=NetworkMiner)**: Pulls files, logins and host details out of a capture. Use it to recover a file that someone sent over the network.

#### Hunt across a network

- **[RITA](https://github.com/activecm/rita)**: Finds machines that call out on a steady beat. Use it to spot malware that checks in every few minutes for weeks.
- **[Malcolm](https://malcolm.fyi/)**: Zeek, Suricata and search dashboards in one package. Use it to search a week of captured traffic without building your own system.
- **[Corelight](https://corelight.com/)** (paid tool): Zeek as a supported product, with sensors and detections. Use it to run Zeek across a large company, with a vendor to call for help.

[Back to contents](#contents)

### Testing and analysis

Prove that a detection works, then decode and write up what you found.

> Run attack simulations only on systems you own or may test.

#### Test your detections

- **[Atomic Red Team](https://www.atomicredteam.io/)**: Short tests, each built to trigger one ATT&CK technique. Use it to test whether one detection really fires.
- **[Apache Caldera](https://caldera.apache.org/)**: Runs a whole attack chain by itself. Formerly MITRE Caldera. Use it to see how far a simulated intruder gets before anyone notices.
- **[AttackIQ](https://www.attackiq.com/)** (paid tool): Tests your defenses on a schedule and reports the gaps. Use it to check every week that your defenses still catch known attacks.
- **[AttackRuleMap](https://attackrulemap.com/)**: Which public rules should fire for each Atomic test. Use it to see which public rule should have caught the test you ran.

#### Practice data and traps

- **[Security Datasets](https://securitydatasets.com/)**: Logs recorded during simulated attacks, ready to query. Use it to practice hunting when you have no attack logs of your own.
- **[EVTX Attack Samples](https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES)**: Windows logs, each showing one attack technique. Use it to test a rule against a real recording of the attack.
- **[Canarytokens](https://canarytokens.org/)**: Bait files and links that alert you when someone opens them. Use it to find out that someone is opening files they should not.
- **[T-Pot](https://github.com/telekom-security/tpotce)**: Many honeypots in one install, with dashboards. Use it to watch what real attackers do to an exposed server.

#### Decode and analyze

- **[CyberChef](https://gchq.github.io/CyberChef/)**: Decodes, decrypts and converts almost anything, inside your own browser. Use it to decode a scrambled PowerShell command from an alert.
- **[MSTICPy](https://msticpy.readthedocs.io/)**: Python toolkit for querying, enriching and charting security data. Use it to write a hunt once and run it again next month.
- **[Unfurl](https://hindsig.ht/unfurl/)**: Takes a long link apart and explains each piece. Use it to find the time hidden in a social media link.
- **[explainshell](https://explainshell.com/)**: Explains each part of a Linux command. Use it to understand a long command from your logs, piece by piece.

#### Cases and automation

- **[DFIR-IRIS](https://www.dfir-iris.org/)**: Shared case notes, timelines and evidence for incidents. You host it. Use it to keep a team's notes and evidence straight during an incident.
- **[TheHive](https://strangebee.com/thehive/)** (paid tool): Case management for security teams. Use it to hand a case from one shift to the next with nothing lost.
- **[Shuffle](https://shuffler.io/)** (free account): Builds automatic workflows between security tools. Use it to look up every new alert before a person opens it.
- **[Tines](https://www.tines.com/)** (free account): Builds automatic workflows without code. Use it to lock an account and open a ticket as soon as an alert fires.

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
| **Home** | Describe what you want to know, name a tool, or paste an address, link, email or hash. The results change as you type, and many tools open with your value filled in. |
| **OSINT, Threat intelligence, Threat hunting** | The tools listed above, one menu for each. They come from the `toolbox` folder. |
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
- **The search stays here.** The app does not save what you type on the home page, or send it anywhere. A link that opens with
  your value filled in does send it to that site.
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

You need Python 3.11 or newer. On Windows, in PowerShell:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python main.py
```

On Fedora, other Linux and macOS:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/python main.py
```

The last command runs the app without Docker. It reads the same `.env` file, and keeps its cases in the `data` folder. Run these scripts
with the same Python:

| Script | What it does |
|---|---|
| `scripts/build_readme.py` | Writes the contents and the tool list on this page from the folders |
| `scripts/check_links.py` | Finds tool links that moved or died |
| `scripts/smoke.py` | Asks every lookup source a harmless question, through a running app |

To add, change or remove a tool, edit its row in the `toolbox` folder, then run `scripts/build_readme.py`.
[toolbox/README.md](toolbox/README.md) explains the format.

To add a source for lookups, write one function in `app/sources/` with the `@source` decorator. Give each fact an honest `origin`:
the place the data was first recorded, or `None` if you cannot tell. Free ones only.

See `NOTICE.md` for third-party credits.
