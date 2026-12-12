# F-03 — A car returns from MAINTENANCE to AUTO without any readiness check

| Field | Value |
|---|---|
| Requirement | EMG-04, CC-04, AC-010-3; claim D-09 / `MaintenanceSet` docstring |
| Location | `cabin/cabin.py:741-742` (`Cabin._on_recovery`, MAINTENANCE branch: `self.hold = None  # Q1: MaintenanceSet(on=False) not required yet`); compare the FAULT_HOLD branch at lines 736-740 |
| Severity | **Medium** — requirement partially met (FAULT_HOLD path is correct); the mode is wrong but motion stays blocked by `_can_move` and Dispatch excludes the car while sensors are invalid. |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing (_Felix, date_). |
| Team 3 verdict | Not sent yet (Team 3 reviews via the shared log) |

## Summary
A supervisor's recovery approval returns a car from MAINTENANCE to AUTO immediately, even if the maintenance was never recorded as done and even with an active sensor fault. The same approval for a FAULT_HOLD car is correctly refused until the faults are cleared.

## Steps
```bash
python qa/probes/conformance/f03_maintenance_exit_skips_readiness.py
```

## Input
Fleet: P1 idle at 10. Run 1: t=1 `MaintenanceSet(on=True, MAINTAINER)`, t=5 `RecoveryRequest(SUPERVISOR)`. Run 2: as run 1 plus t=2 `FaultInjected(POSITION_SENSOR)`. Run 3 (control): t=1 `MOTION_SERIOUS`, t=1.5 cleared, t=2 `POSITION_SENSOR`, t=5 `RecoveryRequest(SUPERVISOR)`.

## Expected
> EMG-04: "A supervisor shall authorize return from FAULT_HOLD **or MAINTENANCE** to AUTO only after the simulation indicates all specified readiness checks have passed."
> Team 3 D-09: "`MaintenanceSet(on=False)` only records the work as done, and return to AUTO still needs `RecoveryApproved`."

Runs 1 and 2 stay in MAINTENANCE (work not recorded done; sensor fault active), like run 3 stays in FAULT_HOLD.

## Actual
Run 1: MAINTENANCE → **AUTO** at t=5. Run 2: MAINTENANCE → **AUTO** at t=5 with `faults=['POSITION_SENSOR']`. Run 3: stays FAULT_HOLD (correct).
`cabin/cabin.py::_on_recovery`: the FAULT_HOLD branch checks faults; the MAINTENANCE branch is `self.hold = None  # Q1: MaintenanceSet(on=False) not required yet`. Their test `test_EMG_04_maintenance_refuses_routes_until_recovery` asserts AUTO after approval alone, i.e. it encodes the gap.

## Evidence
- `qa/evidence/F-03-probe-output.txt`

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
