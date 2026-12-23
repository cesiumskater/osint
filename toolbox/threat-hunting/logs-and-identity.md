# Logs and identity

Collect events in one place, then ask them questions.

## Log platforms

A SIEM gathers logs from everywhere so you can search them together.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Security Onion](https://securityonionsolutions.com/software "siem ids log management home lab free soc")** | free | Network and host monitoring with case tracking, ready to install | build a home lab, or a small company's first monitoring |
| **[Wazuh](https://wazuh.com/ "siem xdr log management agent home lab free soc")** | free | Open-source SIEM with an agent for each computer | watch the computers in a small office for signs of attack |
| **[Elastic Security](https://www.elastic.co/security "siem elk kibana log management search")** | free | Search, detection and endpoint protection that you can host yourself | search logs from many systems in one place |
| **[Splunk](https://www.splunk.com/ "siem spl log management search enterprise security")** | (paid tool) | The best-known log search platform | follow one user or address through every log a large company keeps |
| **[Microsoft Sentinel](https://www.microsoft.com/en-us/security/business/siem-and-xdr/microsoft-sentinel "siem kql azure log management search")** | (paid tool) | Cloud SIEM for Microsoft and other sources | hunt across Microsoft 365, Azure and other logs together |

## Windows event logs

Where most intrusions leave a trail.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Hayabusa](https://github.com/Yamato-Security/hayabusa "evtx event log forensics timeline sigma lateral movement")** | free | Turns Windows logs into one timeline of suspicious events | get an overview of an infected computer's logs in minutes |
| **[Chainsaw](https://github.com/WithSecureLabs/chainsaw "evtx event log forensics search sigma lateral movement")** | free | Searches Windows logs fast, using Sigma rules | check one exported log file when you have no SIEM |
| **[Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon "event log process creation logging sysinternals powershell activity")** | free | Adds detailed process, network and file events to Windows logs | record which program started which, so there is something to hunt in later |
| [Sysmon Modular](https://github.com/olafhartong/sysmon-modular "event log configuration logging") | free | Ready-made Sysmon settings, matched to ATT&CK | start Sysmon with settings that others have already tuned |
| [Windows Security Log Encyclopedia](https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/ "event id 4624 4688 logon meaning evtx") | free | What each Windows event number means | look up what event 4625 means, and which fields matter |

## Accounts and Microsoft 365

Who can reach what, and who already did.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[BloodHound Community Edition](https://github.com/SpecterOps/BloodHound "active directory entra attack path privilege escalation lateral movement permissions kerberoasting")** | free | Draws the paths from an ordinary account to full control | find the one permission that would hand an intruder everything |
| **[Microsoft Extractor Suite](https://github.com/invictus-ir/Microsoft-Extractor-Suite "office 365 azure business email compromise audit log incident response")** | free | Collects Microsoft 365 and Entra logs for an investigation | see what an intruder did in a stolen mailbox |
| [ScubaGear](https://github.com/cisagov/ScubaGear "office 365 audit configuration hardening misconfiguration") | free | Checks Microsoft 365 settings against CISA's baselines | find weak Microsoft 365 settings before an intruder does |

## Cloud accounts

Risky settings and telling events in AWS, Azure and Google Cloud.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Prowler](https://github.com/prowler-cloud/prowler "cloud audit configuration misconfiguration compliance s3 bucket")** | free | Checks AWS, Azure and Google Cloud for risky settings | find a storage bucket that anyone on the internet can open |
| [TrailDiscover](https://traildiscover.cloud/ "cloudtrail aws event log cloud") | free | Which AWS events attackers have really used, and what they mean | decide which AWS events deserve an alert |
