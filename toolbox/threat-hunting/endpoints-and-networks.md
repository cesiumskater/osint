# Endpoints and networks

What happened on a computer, and what crossed the wire.

## Live computers

Ask one question of every machine at once.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Velociraptor](https://docs.velociraptor.app/ "edr endpoint live response dfir forensics linux windows remote collection incident macos")** | free | Hunts across thousands of computers and collects evidence | ask 500 computers whether one file exists on any of them |
| **[osquery](https://osquery.io/ "endpoint sql processes inventory query edr")** | free | Ask a computer about itself in SQL | list every program that starts by itself across your machines |
| **[CrowdStrike Falcon](https://www.crowdstrike.com/en-us/platform/endpoint-security/ "edr xdr endpoint detection response")** | (paid tool) | Endpoint protection with searchable activity records | trace an alert back to the process that started it |
| **[Microsoft Defender](https://www.microsoft.com/en-us/security/microsoft-defender-suite "edr xdr endpoint detection response advanced hunting")** | (paid tool) | Endpoint, email and identity activity, searched in KQL | hunt across computers, mailboxes and accounts with one query |
| **[SentinelOne](https://www.sentinelone.com/ "edr xdr endpoint detection response deep visibility")** | (paid tool) | Endpoint protection that ties events into one story | see the whole chain of events behind one alert |
| [Sysinternals](https://learn.microsoft.com/en-us/sysinternals/ "autoruns process explorer procmon persistence startup") | free | Microsoft's own tools for looking inside Windows | see what a strange process is doing on one computer right now |
| [THOR Lite](https://www.nextron-systems.com/thor-lite/ "ioc yara scan compromise assessment infected") | free account | Scans a computer for known attacker files and traces. You request a free license first | scan a computer that you think was broken into |

## Disk and memory forensics

Work out what happened, and in what order.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Eric Zimmerman's tools](https://ericzimmerman.github.io/ "forensics windows registry shellbags prefetch timeline explorer")** | free | Reads the traces Windows keeps of programs, files and folders | show which programs ran on a computer, and when |
| **[Volatility 3](https://github.com/volatilityfoundation/volatility3 "memory forensics linux windows ram dump analysis rootkit injected hidden process macos")** | free | Finds processes, connections and hidden code in a memory image | find malware that never touched the disk |
| **[Autopsy](https://www.autopsy.com/ "disk forensics deleted files recover image")** | free | Examines a disk image in a normal window | recover deleted files from a copy of a drive |
| **[KAPE](https://www.kroll.com/en/services/cyber/incident-response-recovery/kroll-artifact-parser-and-extractor-kape "forensics triage collection windows artifacts")** | free | Collects and reads key Windows evidence in minutes. Check its license before client work | collect the key evidence before a computer is wiped |
| **[Magnet Axiom](https://www.magnetforensics.com/products/magnet-axiom/ "disk mobile phone forensics evidence recover")** | (paid tool) | Computers, phones and cloud accounts in one case | show how a file moved from someone's phone to their laptop |
| [Timesketch](https://timesketch.org/ "timeline forensics collaborate plaso event") | free | Lets a team work through one shared timeline | let three analysts mark up the same incident at once |
| [UAC](https://github.com/tclahr/uac "linux forensics triage collection incident response macos") | free | Collects evidence from Linux, macOS and other Unix systems | save what a hacked Linux server knows before you restart it |

## Network traffic

Look at the traffic itself.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Wireshark](https://www.wireshark.org/ "pcap packet capture analysis protocol")** | free | Reads captured traffic packet by packet | see exactly what a device sent, and to whom |
| **[Zeek](https://zeek.org/ "network monitoring connection log dns http bro")** | free | Turns traffic into clear logs of every connection | keep a searchable record of every connection without storing all the traffic |
| **[Suricata](https://suricata.io/ "ids intrusion detection prevention network monitoring snort")** | free | Matches traffic against rules, and can block it | raise an alert when known bad traffic crosses your network |
| [NetworkMiner](https://www.netresec.com/?page=NetworkMiner "pcap packet capture extract files forensics") | free | Pulls files, logins and host details out of a capture | recover a file that someone sent over the network |

## Hunt across a network

Find the quiet connection that never stops.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[RITA](https://github.com/activecm/rita "beacon beaconing c2 command and control long connection dns tunneling")** | free | Finds machines that call out on a steady beat | spot malware that checks in every few minutes for weeks |
| **[Malcolm](https://malcolm.fyi/ "pcap network monitoring arkime analysis full packet")** | free | Zeek, Suricata and search dashboards in one package | search a week of captured traffic without building your own system |
| **[Corelight](https://corelight.com/ "ndr network detection response monitoring")** | (paid tool) | Zeek as a supported product, with sensors and detections | run Zeek across a large company, with a vendor to call for help |
