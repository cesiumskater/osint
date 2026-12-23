# Testing and analysis

Prove that a detection works, then decode and write up what you found.

> Run attack simulations only on systems you own or may test.

## Test your detections

Small, safe tests, and recorded attacks to search.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Atomic Red Team](https://www.atomicredteam.io/ "adversary emulation purple team validate detection simulate ransomware")** | free | Short tests, each built to trigger one ATT&CK technique | test whether one detection really fires |
| **[Apache Caldera](https://caldera.apache.org/ "adversary emulation purple team automate red team")** | free | Runs a whole attack chain by itself. Formerly MITRE Caldera | see how far a simulated intruder gets before anyone notices |
| **[Security Datasets](https://securitydatasets.com/ "sample logs mordor practice data test detection")** | free | Logs recorded during simulated attacks, ready to query | practice hunting when you have no attack logs of your own |

## Decode and document

Turn noise into something readable, and keep track of it.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[CyberChef](https://gchq.github.io/CyberChef/ "base64 hex xor deobfuscate convert extract timestamp")** | free | Decodes, decrypts and converts almost anything, inside your own browser | decode a scrambled PowerShell command from an alert |
| **[DFIR-IRIS](https://www.dfir-iris.org/ "case management incident response ticket collaborate")** | free | Shared case notes, timelines and evidence for incidents. You host it | keep a team's notes and evidence straight during an incident |
