# Domains and networks

Who runs a site or an address, what else they run, and what it used to say.

See also: [Attacker infrastructure](../threat-intelligence/attacker-infrastructure.md)

## Domain ownership

Who registered a domain, when, and what else they hold.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[ICANN Lookup](https://lookup.icann.org/ "whois rdap who owns owner registrant registered created expiry domain age")** | free | The official registration record (WHOIS), with registrar, dates and name servers | check whether a shop that claims 20 years in business registered its domain last month <!-- domain `https://lookup.icann.org/en/lookup?name={q}` --> |
| **[ViewDNS](https://viewdns.info/ "whois who owns owner same server shared hosting neighbors ip history")** | free | Reverse WHOIS, reverse IP and past IP addresses in one place | see which other sites sit on the same server as a suspicious one <!-- domain `https://viewdns.info/iphistory/?domain={q}` ip `https://viewdns.info/reverseip/?host={q}&t=1` --> |
| **[DomainTools](https://www.domaintools.com/ "whois history who owns owner iris farsight dnsdb investigate pivot")** | (paid tool) | Years of past WHOIS, hosting and passive DNS records, with risk scores | find who registered a domain before the details were hidden <!-- domain, ip --> |

## IP addresses and networks

Who holds an address, where it sits, and whether it hides someone.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[RIPEstat](https://stat.ripe.net/ "whois who owns owner bgp prefix geolocation report abuse")** | free | Who holds an address or network, its routing history and its abuse contact | find out who should get your abuse report <!-- ip, asn `https://stat.ripe.net/{q}` --> |
| **[IPinfo](https://ipinfo.io/ "ip location geolocation where city country isp who owns owner")** | free | Location, network owner, and whether it is hosting, a VPN or mobile | tell whether a login came from a home connection or a data center <!-- ip, asn `https://ipinfo.io/{q}` --> |
| **[Spur](https://spur.us/ "anonymous anonymizer residential proxy detection")** | free account | Names the VPN or residential proxy service behind an address | explain a login that came from the wrong country <!-- ip `https://spur.us/context/{q}` --> |

## Subdomains and certificates

What else exists under a domain.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[crt.sh](https://crt.sh/ "certificate transparency ct logs ssl tls find subdomains")** | free | Every logged certificate for a domain, which reveals its subdomains. Often slow | find a forgotten test server or login page <!-- domain `https://crt.sh/?q={q}` --> |
| **[Subfinder](https://github.com/projectdiscovery/subfinder "find subdomains enumeration recon attack surface command line projectdiscovery")** | free | Collects subdomains from many passive sources. Runs on your computer | list what a company has online before a security review <!-- domain --> |
| **[SecurityTrails](https://securitytrails.com/ "find subdomains dns history historical records past ip")** | (paid tool) | Past DNS and WHOIS records, and subdomains | find where a site was hosted before it moved behind a protection service <!-- domain `https://securitytrails.com/domain/{q}/dns` --> |

## History, technology and mail

What a site used to say, what it is built with, and how its email is set up.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Wayback Machine](https://web.archive.org/ "internet archive old version deleted removed page past snapshot history")** | free | Old versions of pages, back to 1996 | prove what a page said before it was changed or deleted <!-- domain `https://web.archive.org/web/*/{q}` --> |
| **[BuiltWith](https://builtwith.com/ "tech stack cms analytics tag shared id related sites")** | free | Technology a site uses now and used before, and sites that share its tracking codes | connect two sites that share one analytics code <!-- domain `https://builtwith.com/{q}` --> |
| **[MXToolbox](https://mxtoolbox.com/SuperTool.aspx "mx email setup spoofing blacklist smtp mail server")** | free | Mail servers, SPF, DKIM and DMARC records, and blocklist checks | see whether scammers could send email that seems to come from your domain <!-- domain `https://mxtoolbox.com/SuperTool.aspx?action=mx%3a{q}&run=toolpage` --> |
