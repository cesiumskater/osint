# Attacker infrastructure

From one address or domain to everything else the same people run.

See also: [Domains and networks](../osint/domains-and-networks.md)

## Internet scanners

They have already scanned the internet, so you do not have to touch the target.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Shodan](https://www.shodan.io/ "exposed devices open ports webcam rdp database server attack surface camera cctv iot scan")** | free account | Open services, banners and known flaws on any address | see what your own network shows to the internet <!-- ip `https://www.shodan.io/host/{q}` domain `https://www.shodan.io/domain/{q}` --> |
| **[Censys](https://platform.censys.io/ "exposed devices open ports server attack surface tls webcam camera iot")** | free account | A second, independent scan, strong on certificates and history | find other servers that use the same certificate as a known bad one <!-- ip `https://platform.censys.io/hosts/{q}` --> |
| **[FOFA](https://en.fofa.info/ "exposed devices open ports server attack surface fingerprint webcam camera iot")** | free account | A scanner from China, with its own coverage and device fingerprints | find more servers that show the same fake login page <!-- ip, domain --> |
| **[ZoomEye](https://www.zoomeye.ai/ "exposed devices open ports server attack surface fingerprint")** | free account | Another independent scan, searchable by device and service | find servers that the other scanners missed <!-- ip --> |
| **[Netlas](https://app.netlas.io/ "exposed devices open ports server attack surface whois")** | free account | Scan results joined with DNS and domain registration data | find servers that name your company in a certificate or a page title <!-- ip `https://app.netlas.io/host/{q}/` --> |

## Passive DNS and command servers

Follow shared hosting, certificates and page content from one site to the next.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Validin](https://www.validin.com/ "passive dns history infrastructure pivot related domains attacker")** | free account | DNS history, certificates and page content, built for pivoting | go from one phishing domain to the rest of the campaign <!-- domain, ip --> |
| **[Silent Push](https://www.silentpush.com/ "passive dns history infrastructure pivot related domains attacker")** | free account | DNS and web data for finding attacker sites early | find attacker domains that are set up but not yet in use <!-- domain, ip --> |
| **[Hunt.io](https://hunt.io/ "c2 command and control infrastructure hunting")** | (paid tool) | Tracks live command servers and open attacker folders | see the files an attacker left on an open server <!-- ip, domain --> |
| [ThreatFox](https://threatfox.abuse.ch/browse/ "c2 command and control botnet ioc") | free | Indicators by malware family, including command servers | block what one malware family is using this week <!-- ip, domain `https://threatfox.abuse.ch/browse.php?search=ioc%3A{q}` --> |
| [C2IntelFeeds](https://github.com/drb-ra/C2IntelFeeds "c2 command and control feed blocklist ioc beacon") | free | Lists of live command servers, found by internet scans | raise an alert when a computer in your network contacts a known command server |
