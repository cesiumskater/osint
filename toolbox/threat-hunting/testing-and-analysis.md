# Testing and analysis

Prove that a detection works, then decode and write up what you found.

> Run attack simulations only on systems you own or may test.

## Test your detections

Small, safe tests, one technique at a time.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Atomic Red Team](https://www.atomicredteam.io/ "adversary emulation purple team validate detection simulate ransomware")** | free | Short tests, each built to trigger one ATT&CK technique | test whether one detection really fires |
| **[Apache Caldera](https://caldera.apache.org/ "adversary emulation purple team automate red team")** | free | Runs a whole attack chain by itself. Formerly MITRE Caldera | see how far a simulated intruder gets before anyone notices |
| **[AttackIQ](https://www.attackiq.com/ "breach attack simulation validate controls")** | (paid tool) | Tests your defenses on a schedule and reports the gaps | check every week that your defenses still catch known attacks |
| [AttackRuleMap](https://attackrulemap.com/ "sigma splunk validate detection coverage") | free | Which public rules should fire for each Atomic test | see which public rule should have caught the test you ran |

## Practice data and traps

Recorded attacks to search, and bait to leave out.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Security Datasets](https://securitydatasets.com/ "sample logs mordor practice data test detection")** | free | Logs recorded during simulated attacks, ready to query | practice hunting when you have no attack logs of your own |
| [EVTX Attack Samples](https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES "sample logs event log practice data test detection") | free | Windows logs, each showing one attack technique | test a rule against a real recording of the attack |
| [Canarytokens](https://canarytokens.org/ "honeytoken honeypot deception trap tripwire alert") | free | Bait files and links that alert you when someone opens them | find out that someone is opening files they should not |
| [T-Pot](https://github.com/telekom-security/tpotce "honeypot deception sensor collect attacks") | free | Many honeypots in one install, with dashboards | watch what real attackers do to an exposed server |

## Decode and analyze

Turn noise into something readable.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[CyberChef](https://gchq.github.io/CyberChef/ "base64 hex xor deobfuscate convert extract timestamp string")** | free | Decodes, decrypts and converts almost anything, inside your own browser | decode a scrambled PowerShell command from an alert |
| **[MSTICPy](https://msticpy.readthedocs.io/ "jupyter notebook python sentinel splunk hunt automate")** | free | Python toolkit for querying, enriching and charting security data | write a hunt once and run it again next month |
| [Unfurl](https://hindsig.ht/unfurl/ "url decode timestamp parse tracking parameters") | free | Takes a long link apart and explains each piece | find the time hidden in a social media link |
| [explainshell](https://explainshell.com/ "bash command line what does this do linux explain") | free | Explains each part of a Linux command | understand a long command from your logs, piece by piece |

## Cases and automation

Keep track, and stop repeating yourself.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[DFIR-IRIS](https://www.dfir-iris.org/ "case management incident response ticket collaborate write report")** | free | Shared case notes, timelines and evidence for incidents. You host it | keep a team's notes and evidence straight during an incident |
| **[TheHive](https://strangebee.com/thehive/ "case management incident response ticket soar")** | (paid tool) | Case management for security teams | hand a case from one shift to the next with nothing lost |
| [Shuffle](https://shuffler.io/ "soar automate playbook orchestration soc") | free account | Builds automatic workflows between security tools | look up every new alert before a person opens it |
| [Tines](https://www.tines.com/ "soar automate playbook orchestration soc") | free account | Builds automatic workflows without code | lock an account and open a ticket as soon as an alert fires |
