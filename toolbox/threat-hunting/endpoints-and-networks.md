# Endpoints and networks

What happened on a computer, and what crossed the wire.

## Live computers

Ask one question of every machine at once.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Velociraptor](https://docs.velociraptor.app/ "edr endpoint live response dfir forensics linux mac windows remote collection incident")** | free | Hunts across thousands of computers and collects evidence | ask 500 computers whether one file exists on any of them |
| **[osquery](https://osquery.io/ "endpoint sql processes inventory query edr")** | free | Ask a computer about itself in SQL | list every program that starts by itself across your machines |
| **[CrowdStrike Falcon](https://www.crowdstrike.com/en-us/platform/endpoint-security/ "edr xdr endpoint detection response")** | (paid tool) | Endpoint protection with searchable activity records | trace an alert back to the process that started it |

## Disk, memory and timelines

Work out what happened, and in what order.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Eric Zimmerman's tools](https://ericzimmerman.github.io/ "forensics windows registry shellbags prefetch timeline explorer")** | free | Reads the traces Windows keeps of programs, files and folders | show which programs ran on a computer, and when |
| **[Volatility 3](https://github.com/volatilityfoundation/volatility3 "memory forensics linux mac windows ram dump analysis rootkit injected hidden process")** | free | Finds processes, connections and hidden code in a memory image | find malware that never touched the disk |
| **[Autopsy](https://www.autopsy.com/ "disk forensics deleted files recover image")** | free | Examines a disk image in a normal window | recover deleted files from a copy of a drive |
| **[KAPE](https://www.kroll.com/en/services/cyber/incident-response-recovery/kroll-artifact-parser-and-extractor-kape "forensics triage collection windows artifacts")** | free | Collects and reads key Windows evidence in minutes. Check its license before client work | collect the key evidence before a computer is wiped |

## Network traffic

Read the traffic, and find the quiet connection that never stops.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Wireshark](https://www.wireshark.org/ "pcap packet capture analysis protocol")** | free | Reads captured traffic packet by packet | see exactly what a device sent, and to whom |
| **[Zeek](https://zeek.org/ "network monitoring connection log dns http bro")** | free | Turns traffic into clear logs of every connection | keep a searchable record of every connection without storing all the traffic |
| **[Suricata](https://suricata.io/ "ids intrusion detection prevention network monitoring snort")** | free | Matches traffic against rules, and can block it | raise an alert when known bad traffic crosses your network |
| **[RITA](https://github.com/activecm/rita "beacon beaconing c2 command and control long connection dns tunneling")** | free | Finds machines that call out on a steady beat | spot malware that checks in every few minutes for weeks |
