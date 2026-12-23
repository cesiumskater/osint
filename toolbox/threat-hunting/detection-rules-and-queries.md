# Detection rules and queries

Ready-made searches, and tools to write your own.

## Rule libraries

Read the rule before you trust it.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Sigma rules](https://github.com/SigmaHQ/sigma "sigmahq siem detection engineering hunt query")** | free | Thousands of detection rules that work with most log systems | start from a tested rule instead of a blank page |
| **[Elastic detection rules](https://github.com/elastic/detection-rules "siem detection engineering hunt query eql")** | free | Elastic's own rules, with notes on how to investigate each one | learn how to investigate an alert, not only how to raise one |
| **[Splunk Security Content](https://research.splunk.com/ "siem detection engineering hunt query spl")** | free | Splunk's searches, grouped into stories about real attacks | load searches for a threat that is in the news |
| **[Microsoft Sentinel content](https://github.com/Azure/Azure-Sentinel "siem detection engineering hunt query kql defender azure")** | free | Detections and hunting queries from Microsoft and the community | find a ready query for Microsoft 365 or Azure logs |
| **[SOC Prime](https://socprime.com/ "siem detection engineering hunt query sigma")** | (paid tool) | A large market of rules, translated for your system | find a ready rule for a threat that was reported this week |
| [KQL Search](https://www.kqlsearch.com/ "siem hunt query kql azure microsoft") | free | Finds shared queries for Sentinel and Defender | start a hunt in Defender from somebody else's working query |
| [YARA Forge](https://yarahq.github.io/ "malware file scan signature rules") | free | One tested bundle of public YARA rules | scan a folder of suspicious files with rules others have tested |

## Write and convert rules

Turn one idea into a query your system understands.

| Tool | Access | What it gives you | Use it to |
|---|---|---|---|
| **[Detection Studio](https://detection.studio/ "convert sigma splunk elastic sentinel kql spl translate query")** | free | Write Sigma rules in the browser and convert them for most log systems | turn one Sigma rule into a query for your own system |
| [Uncoder IO](https://github.com/UncoderIO/Uncoder_IO "convert sigma splunk elastic sentinel kql spl translate query") | free | Translates rules between query languages. Runs on your computer | take your rules with you when you change log systems |
| [regex101](https://regex101.com/ "regular expression pattern match test") | free | Tests and explains regular expressions. Paste nothing private | test a pattern on sample log lines before you put it in a rule |
