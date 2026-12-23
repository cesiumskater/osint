# Attacker infrastructure

From one address or domain to everything else the same people run.

See also: [Domains and networks](../osint/domains-and-networks.md)

## Internet scanners

They have already scanned the internet, so you do not have to touch the target.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Shodan](https://www.shodan.io/ "exposed devices open ports webcam rdp database server attack surface camera cctv iot")** | free account | Open services, banners and known flaws on any address | see what your own network shows to the internet <!-- ip `https://www.shodan.io/host/{q}` domain `https://www.shodan.io/domain/{q}` --> |
| **[Censys](https://platform.censys.io/ "exposed devices open ports server attack surface tls webcam camera iot")** | free account | A second, independent scan, strong on certificates and history | find other servers that use the same certificate as a known bad one <!-- ip `https://platform.censys.io/hosts/{q}` --> |
| **[FOFA](https://en.fofa.info/ "exposed devices open ports server attack surface fingerprint webcam camera iot")** | free account | A scanner from China, with its own coverage and device fingerprints | find more servers that show the same fake login page <!-- ip, domain --> |

## Passive DNS and command servers

Follow shared hosting, certificates and page content from one site to the next.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Validin](https://www.validin.com/ "passive dns history infrastructure pivot related domains")** | free account | DNS history, certificates and page content, built for pivoting | go from one phishing domain to the rest of the campaign <!-- domain, ip --> |
| **[Silent Push](https://www.silentpush.com/ "passive dns history infrastructure pivot related domains")** | free account | DNS and web data for finding attacker sites early | find attacker domains that are set up but not yet in use <!-- domain, ip --> |
| **[Hunt.io](https://hunt.io/ "c2 command and control infrastructure hunting")** | (paid tool) | Tracks live command servers and open attacker folders | see the files an attacker left on an open server <!-- ip, domain --> |
