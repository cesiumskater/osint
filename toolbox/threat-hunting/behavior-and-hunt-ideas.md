# Behavior and hunt ideas

What attackers do, and where to start looking.

See also: [Actor profiles](../threat-intelligence/actors-and-reports.md#actor-profiles)

## Attacker behavior

A shared vocabulary for what attackers do.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[MITRE ATT&CK](https://attack.mitre.org/ "mitre attack framework tactics techniques procedures ttp map matrix behavior")** | free | Known attacker techniques, with how to detect them and who uses them | name what you saw in words every other analyst knows |
| [ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/ "mitre attack framework heatmap layer map coverage gap") | free | Color in the ATT&CK matrix to show coverage or compare groups | show a manager which techniques you cannot detect yet |
| [MITRE D3FEND](https://d3fend.mitre.org/ "defense countermeasure mitigation map defend against technique prevent") | free | Defenses, matched to the techniques they counter | find a defense against a technique you cannot block today |
| [CTID Mappings Explorer](https://ctid.mitre.org/mappings "mitre attack framework nist 800-53 aws azure controls compliance map coverage") | free | Links ATT&CK techniques to security controls and cloud features | show an auditor which attacks a NIST control covers |

## Hunt ideas

Borrow a good question, then ask it of your own logs.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[HEARTH](https://hearth.thorcollective.com/ "hypothesis hypotheses where to start hunt plan peak")** | free | Hundreds of hunt ideas from the community, ready to borrow | pick your next hunt when you have an hour and no idea |
| **[Threat Hunter Playbook](https://threathunterplaybook.com/ "hypothesis hypotheses lateral movement credential dumping notebook windows")** | free | Full hunts, from the idea to working queries | watch how an experienced hunter works through a question |
| [DeTT&CT](https://github.com/rabobank-cdc/DeTTECT "coverage gap visibility data sources measure") | free | Scores what your logs let you see against ATT&CK | find the techniques that your logs could never show |

## Abused built-in tools

Normal programs that attackers borrow so they blend in.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[LOLBAS](https://lolbas-project.github.io/ "living off the land lolbin powershell certutil suspicious command")** | free | Windows programs that attackers misuse, with example commands | check whether a Windows program in an alert is being misused |
| **[GTFOBins](https://gtfobins.org/ "living off the land lolbin linux privilege escalation shell suspicious command")** | free | The same idea for Linux and Unix | see why an ordinary Linux command in your logs may not be harmless |
| [LOLDrivers](https://www.loldrivers.io/ "living off the land byovd kernel driver edr killer") | free | Vulnerable and malicious Windows drivers, with hashes | check whether a driver on your network is known to be abused |
| [LOLRMM](https://lolrmm.io/ "living off the land remote access anydesk teamviewer screenconnect persistence") | free | Remote support tools that intruders install to stay in | spot an AnyDesk or TeamViewer that your IT team never installed |
