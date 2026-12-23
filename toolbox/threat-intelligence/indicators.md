# Indicators

Check an address, link, file hash or email before you act on it.

> Treat live links and files as dangerous. Look up a hash instead of uploading the file, and write links as hxxp://example[.]com so nobody clicks them.

## All-in-one lookups

Start here with anything from an alert.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[VirusTotal](https://www.virustotal.com/ "vt is it malicious safe malware scan reputation file link url virus ioc hash")** | free | Verdicts from dozens of security engines, with related files and domains. Uploads are shared | decide in a minute whether an alert deserves more of your time <!-- ip `https://www.virustotal.com/gui/ip-address/{q}` domain `https://www.virustotal.com/gui/domain/{q}` hash `https://www.virustotal.com/gui/file/{q}` --> |
| **[LevelBlue OTX](https://otx.alienvault.com/ "open threat exchange pulse is it malicious reputation ioc")** | free account | Community reports that mention your indicator. Formerly AlienVault OTX | see which campaign an address from your logs was linked to <!-- ip `https://otx.alienvault.com/indicator/ip/{q}` domain `https://otx.alienvault.com/indicator/domain/{q}` hash `https://otx.alienvault.com/indicator/file/{q}` cve `https://otx.alienvault.com/indicator/cve/{q}` --> |
| **[Pulsedive](https://pulsedive.com/ "is it malicious reputation enrichment ioc enrich indicator")** | free account | Risk, registration and linked threats for an indicator | find other domains linked to the one in your alert <!-- ip, domain --> |
| **[Google Threat Intelligence](https://cloud.google.com/security/products/threat-intelligence "is it malicious enrichment ioc actor mandiant")** | (paid tool) | VirusTotal's full data joined with Mandiant's research on attackers | learn which group uses the malware you just found <!-- ip, domain, hash --> |
| **[Recorded Future](https://www.recordedfuture.com/ "is it malicious enrichment ioc actor vulnerability monitoring")** | (paid tool) | Risk scores and context from technical, open and dark web sources | rank a long list of indicators by risk <!-- ip, domain, hash, cve --> |
| [Cisco Talos](https://talosintelligence.com/ "is it malicious sender score spam") | free | Reputation and email volume for an address or domain | see whether an address suddenly sends far more email than usual <!-- ip, domain `https://talosintelligence.com/reputation_center/lookup?search={q}` --> |

## IP reputation

Is an address attacking everyone, or only you?

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[GreyNoise](https://viz.greynoise.io/ "is it malicious scanner noise false positive alert")** | free | Tells mass scanning apart from attacks aimed at you | clear the alerts about scanners that hit everyone <!-- ip `https://viz.greynoise.io/ip/{q}` --> |
| **[AbuseIPDB](https://www.abuseipdb.com/ "is it malicious blacklist brute force report abuse")** | free | Attack reports from other defenders | check an address that keeps failing to log in <!-- ip `https://www.abuseipdb.com/check/{q}` --> |
| [CrowdSec](https://app.crowdsec.net/cti "is it malicious blacklist brute force") | free | What an address was seen attacking, from a shared network of sensors | tell whether an address guesses passwords or scans websites <!-- ip `https://app.crowdsec.net/cti/{q}` --> |
| [SANS Internet Storm Center](https://isc.sans.edu/ "is it malicious dshield news") | free | Attack reports from sensors worldwide, and a daily diary | check whether others see the same odd traffic today <!-- ip `https://isc.sans.edu/ipinfo/{q}` --> |
| [Spamhaus](https://check.spamhaus.org/ "blacklist spam blocklist mail") | free | A widely used blocklist, with the reason for each entry | find out why other mail servers refuse yours, and how to get off the list <!-- ip, domain `https://check.spamhaus.org/results/?query={q}` --> |

## Links and phishing

Look at a link without opening it yourself.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[urlscan.io](https://urlscan.io/ "is this link safe suspicious website url screenshot scam")** | free | Screenshots and past scans of a page. New scans are public unless you change that | see what the link in a suspicious text message really opens <!-- domain `https://urlscan.io/domain/{q}` ip `https://urlscan.io/ip/{q}` asn `https://urlscan.io/asn/{q}` --> |
| **[URLhaus](https://urlhaus.abuse.ch/browse/ "is this link safe malicious url download payload")** | free | Links that are spreading malware now | check whether a download link is known to deliver malware <!-- domain, ip `https://urlhaus.abuse.ch/host/{q}/` --> |
| [dnstwist](https://dnstwist.it/ "typosquatting lookalike fake domain impersonation brand protection homoglyph") | free | Finds registered look-alikes of a domain | find fake versions of your domain before your customers do <!-- domain --> |
| [Cloudflare URL Scanner](https://radar.cloudflare.com/scan "is this link safe suspicious website screenshot scam") | free | Opens a link for you and reports what it loaded | see which other sites a suspicious page pulls its code from <!-- domain --> |
| [PhishTank](https://phishtank.org/ "is this link safe scam fake login") | free | Phishing sites reported and voted on by volunteers | see whether others have confirmed that a page is phishing <!-- domain --> |

## Suspicious email

Check a message you received.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Sublime EML Analyzer](https://analyzer.sublime.security/ "phishing message headers attachment scam is this email real")** | free | Runs a saved email through detection rules and says what looks wrong | show a colleague why an email is phishing |
| [Google Messageheader](https://toolbox.googleapps.com/apps/messageheader/ "email headers trace sender spoofed real") | free | Shows the path an email took, from its headers | see which server an email really came from |
