# F-67 — A door obstruction reopens the door but raises no alert

| Field | Value |
|---|---|
| Requirement | SRS 7.5 sensor table, row *Door obstruction*: "Safe reversal during closing — Re-open and generate alert event" |
| Location | `cabin/cabin.py:716`–`:720` (`_on_fault`, OBSTRUCTION branch); `contracts/enums.py:175` (`AlertKind.OBSTRUCTION`, never used) |
| Severity | **Medium** — rubric: requirement partially met. The safety half (reopen, DOOR-04) works; the alert half is missing. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Probe and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

_Possible overlap: Hien (WS-B, door scenarios) and Felix (matrix, 7.5). Settle at the sync._

## Summary
An obstruction while the doors close correctly reopens them at the same instant. The operator gets no alert. The contract defines `AlertKind.OBSTRUCTION`, but no module ever sends it, and no test asks for it.

## Steps
```bash
python qa/probes/mutation/probe_obstruction_alert.py
```

## Input
Scenario AT-01 with `FaultInjected(P1, OBSTRUCTION)` at 13.5 s, while the doors close at floor 27. For comparison, the same run with `DOOR_LOCK_LOSS`.

## Expected
> SRS 7.5: Re-open **and generate alert event**.

The door reopens and one alert reaches the operator.

## Actual
| Injected at 13.5 s | Door | Alert messages | Alerts shown to the operator |
|---|---|---|---|
| OBSTRUCTION | reopened at 13.5 s | none | none |
| DOOR_LOCK_LOSS | — | SENSOR | SENSOR |

Team 3 may argue that the `DOOR_REOPENED` service event is the "alert event". It is written to the log, but it is not an alert: it does not appear in the operator's alert list, while a lock loss or a sensor fault does.

## Evidence
- `qa/evidence/F-67-obstruction-alert.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
