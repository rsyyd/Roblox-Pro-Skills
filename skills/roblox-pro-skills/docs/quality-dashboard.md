# Quality Dashboard

```text
Project: <name>  Build: <id>  Date: <YYYY-MM-DD>  Mode: <official MCP | local bridge | static>

TECHNICAL
  Remote pipeline: <n/n handlers pass / n unverified>
  Persistence: <round-trip / kill-test / migration / receipt results>
  Static: <tools, files, pass/fail>
  Perf: <target device, frame ms, memory, network>

VISUAL
  Screens: <list>
  Device captures: <phone / tablet / 1080p / 4K>
  UI checks: <contrast / targets / states>
  Map: <route / landmarks / composition / part count>

TEST
  Unit: <pass / fail / unverified>
  Integration: <pass / fail / unverified>
  Play: <server+client count, observed loop>
  Load: <concurrency, numbers>

PUBLISH GATE
  A Function: <rows passed / total>
  B Quality: <rows passed / total>
  C Policy: <rows passed / total>
  D Delivery: <rows passed / total>

Open findings: <Critical / High / Medium / Low>
Unverified: <line per item, reason>
Verdict: <blocked | ready for explicit user publish instruction>
```

The dashboard is a record, not a score. A high percentage does not waive a Critical finding.
