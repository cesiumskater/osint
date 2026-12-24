# Platforms and sharing

Store what you learn, get it from others, and pass it on.

## Threat intelligence platforms

One place to keep indicators, reports and the links between them.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[MISP](https://www.misp-project.org/ "tip platform share ioc database manage")** | free | Store, link and share indicators with other organizations. You host it | share indicators with partners without emailing spreadsheets |
| **[OpenCTI](https://filigran.io/products/opencti "tip platform stix database manage graph")** | free | Links actors, campaigns and indicators in one knowledge base. You host it | show how one campaign connects actors, malware and victims |
| **[Anomali](https://www.anomali.com/ "tip platform threatstream manage ioc")** | (paid tool) | Commercial platform that matches intelligence against your own logs | learn that an address in last month's logs has turned out to be hostile |
| [IntelOwl](https://intelowlproject.github.io/ "automate enrichment ioc lookup enrich indicator") | free | Sends one indicator to many services at once. You host it | save yourself from opening twenty tabs for one alert |

## Free feeds

Lists you can load into your own tools.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[abuse.ch](https://abuse.ch/ "ioc feed blocklist urlhaus threatfox download")** | free account | Feeds of malware links, samples and command servers | block known malware sites at your own firewall |
| [Emerging Threats Open](https://rules.emergingthreats.net/open/ "ioc feed suricata snort ids rules") | free | Network detection rules and address lists | give a new Suricata sensor its first set of rules |
| [FireHOL IP Lists](https://iplists.firehol.org/ "ioc feed blocklist firewall") | free | Tracks hundreds of public blocklists: size, age, changes and overlap | judge a blocklist before you trust it on your firewall |

## Sharing and standards

Join others, and speak the same language.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| [National Council of ISACs](https://www.nationalisacs.org/ "isac health financial sector community share indicators") | free | Finds the sharing group for your industry | find the group that warns hospitals, banks or utilities like yours |
| [CISA Automated Indicator Sharing](https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/automated-indicator-sharing-ais "ais taxii share indicators ioc feed") | free account | Machine-to-machine sharing run by the US government. You sign an agreement to join | receive indicators from the US government as they come in |
| [STIX and TAXII](https://oasis-open.github.io/cti-documentation/ "share indicators format schema standard") | free | The standard format for intelligence, and the standard way to send it | connect two platforms so that they pass each other indicators |
| [Traffic Light Protocol](https://www.first.org/tlp/ "tlp red amber green clear marking share") | free | What each color lets you share, and with whom | know whether you may forward a report marked amber |
