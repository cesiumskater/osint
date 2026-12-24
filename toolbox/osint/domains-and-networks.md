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

Who holds an address, and how traffic reaches it.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[RIPEstat](https://stat.ripe.net/ "whois who owns owner bgp prefix geolocation report abuse")** | free | Who holds an address or network, its routing history and its abuse contact | find out who should get your abuse report <!-- ip, asn `https://stat.ripe.net/{q}` --> |
| **[IPinfo](https://ipinfo.io/ "ip location geolocation where city country isp who owns owner")** | free | Location, network owner, and whether it is hosting, a VPN or mobile | tell whether a login came from a home connection or a data center <!-- ip, asn `https://ipinfo.io/{q}` --> |
| **[Hurricane Electric BGP Toolkit](https://bgp.he.net/ "asn prefix peers whois who owns owner reverse dns")** | free | A network's address ranges, neighbors and hosted names | list every address range that a hosting company runs <!-- ip `https://bgp.he.net/ip/{q}` asn `https://bgp.he.net/{q}` --> |
| **[BGP.Tools](https://bgp.tools/ "asn prefix upstream whois who owns owner live routing")** | free | Who announces an address, and through whom. May ask you to sign in | see which networks carry the traffic of a shady hosting company <!-- ip, asn --> |

## VPNs and Tor

Whether someone is hiding behind an address, with a VPN, a proxy or Tor.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Spur](https://spur.us/ "anonymous anonymizer residential proxy detection")** | free account | Names the VPN or residential proxy service behind an address | explain a login that came from the wrong country <!-- ip `https://spur.us/context/{q}` --> |
| [Tor Relay Search](https://metrics.torproject.org/rs.html "exit node onion anonymous") | free | Shows whether an address is a Tor relay now | explain a login or a scan that came through Tor today <!-- ip `https://metrics.torproject.org/rs.html#search/{q}` --> |
| [ExoneraTor](https://metrics.torproject.org/exonerator.html "exit node onion history") | free | Shows whether an address was a Tor relay on a past date | check an address in an old log against the date of the entry <!-- ip --> |

## Subdomains and certificates

What else exists under a domain.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[crt.sh](https://crt.sh/ "certificate transparency ct logs ssl tls find subdomains")** | free | Every logged certificate for a domain, which reveals its subdomains. Often slow | find a forgotten test server or login page <!-- domain `https://crt.sh/?q={q}` --> |
| **[Subfinder](https://github.com/projectdiscovery/subfinder "find subdomains enumeration recon attack surface command line projectdiscovery")** | free | Collects subdomains from many passive sources. Runs on your computer | list what a company has online before a security review <!-- domain --> |
| **[OWASP Amass](https://github.com/owasp-amass/amass "find subdomains enumeration attack surface asset discovery recon command line")** | free | Maps an organization's domains and networks. Stay in passive mode unless you may scan | find the forgotten corners of a large network before an approved test <!-- domain --> |
| **[DNSDumpster](https://dnsdumpster.com/ "find subdomains hosts network map")** | free | DNS records and subdomains, drawn as a map | get a quick picture of a company's web, mail and name servers <!-- domain --> |
| **[SecurityTrails](https://securitytrails.com/ "find subdomains dns history historical records past ip")** | (paid tool) | Past DNS and WHOIS records, and subdomains | find where a site was hosted before it moved behind a protection service <!-- domain `https://securitytrails.com/domain/{q}/dns` --> |

## DNS and mail records

How a domain's names and email are set up right now.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[MXToolbox](https://mxtoolbox.com/SuperTool.aspx "mx email setup spoofing blacklist smtp mail server")** | free | Mail servers, SPF, DKIM and DMARC records, and blocklist checks | see whether scammers could send email that seems to come from your domain <!-- domain `https://mxtoolbox.com/SuperTool.aspx?action=mx%3a{q}&run=toolpage` --> |
| [Google Admin Toolbox Dig](https://toolbox.googleapps.com/apps/dig/ "dns lookup nslookup resolve a aaaa txt ns cname") | free | Live DNS records in the browser | see which address a domain points to right now, without installing anything <!-- domain `https://toolbox.googleapps.com/apps/dig/#A/{q}` --> |

## History and technology

What a site used to say, and what it is built with.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Wayback Machine](https://web.archive.org/ "internet archive old version deleted removed page past snapshot history changes")** | free | Old versions of pages, back to 1996 | prove what a page said before it was changed or deleted <!-- domain `https://web.archive.org/web/*/{q}` --> |
| **[BuiltWith](https://builtwith.com/ "tech stack cms analytics tag shared id related sites website technology")** | free | Technology a site uses now and used before, and sites that share its tracking codes | connect two sites that share one analytics code <!-- domain `https://builtwith.com/{q}` --> |
| **[Web Check](https://web-check.xyz/ "summary report overview security headers")** | free | DNS, certificate, headers and technology on one page. Contacts the site itself | size up an unfamiliar online shop in a minute <!-- domain `https://web-check.xyz/check/{q}` --> |
| **[PublicWWW](https://publicwww.com/ "source code search analytics adsense id snippet related sites similar")** | free | Searches the code of web pages, so one tracking ID can lead to sister sites | find every shop that loads the same card-stealing script <!-- domain `https://publicwww.com/websites/{q}/` --> |
