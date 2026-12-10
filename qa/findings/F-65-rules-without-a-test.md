# F-65 — Five rules, two of them safety guards, can be deleted without a test failing

| Field | Value |
|---|---|
| Requirement | EMG-02 and DOOR-05 (no normal door opening in a fault hold); SEN-02 and SEN-05 (no handoff on conflicting evidence); CC-04 / EMG-04 (a *supervisor* authorizes recovery); SEN-01 (door-zone reading); DC-05 / D-13 (tie-break) |
| Location | `cabin/cabin.py:520`, `:779`, `:324`; `control_center/permissions.py:39`; `dispatch/controller.py:463` |
| Severity | **Low** — the code obeys all five rules today. If a later change removes one, the suite will not say so. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Probe, mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

## Summary
We made 34 changes that remove or weaken a guard in the modules, one at a time; 24 were caught. Of the ten survivors, three are real gaps (G06, G11, G31), one belongs to F-60 (G19) and six are explained below. Two more gaps (T09, T10) come from tests whose body is narrower than their name. In all five the rule matters, the code is right, and no test notices when the rule is gone.

## Steps
```bash
python qa/probes/mutation/probe_untested_guards.py              # a second: G06 and G11 matter
python qa/probes/mutation/run_mutations.py G06 G11 G31 T09 T10   # about 5 minutes
```

## Input
G06: P1 idle at floor 12, `MOTION_SERIOUS` at 1 s, door-open button at 2 s. G11: P1 drains its passenger at floor 5 before a freight mission; `SENSOR_CONFLICT` at 45.2 s, the passenger leaves at 46 s.

## Expected
> EMG-02: "Cabin shall enter FAULT_HOLD, inhibit movement and normal door opening". SEN-05: a handoff requires "non-conflicting load/door-zone evidence". CC-04 / EMG-04: a supervisor authorizes the return to service.

The code obeys, and at least one test fails when the rule is removed.

## Actual
| Mutation | Rule removed | Code as is | With the rule removed | Suite |
|---|---|---|---|---|
| G06 | no door opening in FAULT_HOLD | door stays closed | door opens at 3.0 s | 671 passed |
| G11 | no handoff while a sensor is invalid | no handoff | `HANDOFF_OK` at 46.0 s | 671 passed |
| G31 | only SUPERVISOR may recover a car | — | Control Center also accepts MAINTAINER | 671 passed |
| T09 | `door_zone` false away from a landing | — | always reported true | 671 passed |
| T10 | equal ETA: the car with fewer stops wins (D-13) | — | stop count ignored | 671 passed |

G31: tests only try the role OPERATOR at Control Center. The API refuses MAINTAINER before that, so the second check is the untested one. T09: the stress test's "doors only in a door zone" invariant trusts this same reading.


**Survivors that are not gaps.** Recorded so that every survivor is accounted for; we do not count these against Team 3.

| Mutation | Why no test can notice |
|---|---|
| G02, G03, G05 | `_can_move` checks the same faults three times (`STOPPING_FAULTS` already contains the sensor faults and the lock loss). Removing one changes nothing. Removing all three (G34) makes **38 tests fail**. |
| G04 | An overloaded car keeps its doors open (`_must_hold_open`), so it never reaches the load check in `_can_move`. Removing the door rule (G08) is caught. |
| G26 | During a fire every car reports mode FIRE, which already excludes it from planning; that exclusion is tested. |
| G30 | A car on a mission is also excluded by its own telemetry (`mission_id`) and, before that, by its open proposal. |

The reasons for G04, G26 and G30 come from reading the code; only the G02 / G03 / G05 group was confirmed by a run.


## Evidence
- `qa/evidence/F-65-untested-guards.txt`, `qa/evidence/D2-handoff-guard.txt`
- `qa/evidence/D1-mutation-G06.txt`, `-G11.txt`, `-G31.txt`, `-T09.txt`, `-T10.txt`, `-G34.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
