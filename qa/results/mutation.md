# D-1 Mutation probing — Team 3 suite @ `b05f50b`

Owner: Cuong. One change at a time, each in a throwaway `git worktree` of `b05f50b` (never in this
checkout, SETUP.md §6), then Team 3's whole suite with plain `pytest -q`. A mutation that leaves
the suite green "survives". Runner: `python qa/probes/mutation/run_mutations.py [ids]`; list of
changes: `qa/probes/mutation/mutations.py`. Control run C00 (nothing changed): 671 passed, 1 skipped.

## Summary
| Group | What was changed | Mutations | Caught | Survived |
|---|---|---|---|---|
| C | constants and sets in `contracts/config.py` (the task in the plan) | 43 | 36 | 7 |
| G | guards and rules in the modules | 34 | 24 | 10 |
| T | code behind tests that looked narrower than their name | 13 | 2 | 11 |
| | **Total** | **90** | **62** | **28** |

- **C is the fair measure of the suite: 36 of 43 caught (84%).** Group T was chosen *because* we expected
  survivors, so the total must not be quoted as a detection rate.
- Every survivor is in a finding. Six of them (marked *no gap*) cannot be noticed by any test,
  because another guard does the same job. F-65 explains each one and says which were confirmed by a run.
- 21 of the caught mutations are caught by exactly one test.

## C — constants (`contracts/config.py`)
| # | Constant | Change | Diff | Suite result | Survived? | Requirement | Finding |
|---|---|---|---|---|---|---|---|
| C01 | `FLOORS` | `40` → `41` | [diff](../evidence/D1-mutation-C01.txt) | 2 failed | no | SYS-01, CC-03 | — |
| C02 | `MIN_FLOOR` | `1` → `2` | [diff](../evidence/D1-mutation-C02.txt) | 32 failed, 2 errors | no | SYS-01, SYS-03 | — |
| C03 | `MAX_FLOOR` | `40` → `41` | [diff](../evidence/D1-mutation-C03.txt) | 10 failed | no | SYS-01, SYS-03 | — |
| C04 | `SECONDS_PER_FLOOR` | `2.0` → `2.5` | [diff](../evidence/D1-mutation-C04.txt) | 73 failed, 2 errors | no | 2.4, eq. (1) | — |
| C05 | `DWELL_S` | `6.0` → `7.0` | [diff](../evidence/D1-mutation-C05.txt) | 28 failed | no | 2.4, eq. (2) | — |
| C06 | `DOOR_OPENING_S` | `1.0` → `2.0` | [diff](../evidence/D1-mutation-C06.txt) | 41 failed, 2 errors | no | D-03 | — |
| C07 | `DOOR_OPEN_S` | `4.0` → `3.0` | [diff](../evidence/D1-mutation-C07.txt) | 29 failed | no | DOOR-03, D-03 | — |
| C08 | `INSERT_CUTOFF_FLOORS` | `1.0` → `0.5` | [diff](../evidence/D1-mutation-C08.txt) | 3 failed | no | MOVE-06 | — |
| C09 | `INSERT_CUTOFF_FLOORS` | `1.0` → `1.5` | [diff](../evidence/D1-mutation-C09.txt) | 10 failed, 2 errors | no | MOVE-06 | — |
| C10 | `FULL_LOAD_KG` | `900.0` → `950.0` | [diff](../evidence/D1-mutation-C10.txt) | 5 failed | no | CB-02, SEN-03 | — |
| C11 | `FULL_LOAD_KG` | `900.0` → `850.0` | [diff](../evidence/D1-mutation-C11.txt) | 1 failed | no | CB-02, SEN-03 | — |
| C12 | `MAX_LOAD_KG` | `1000.0` → `1050.0` | [diff](../evidence/D1-mutation-C12.txt) | 5 failed | no | CB-02, SEN-03 | — |
| C13 | `MAX_LOAD_KG` | `1000.0` → `950.0` | [diff](../evidence/D1-mutation-C13.txt) | 4 failed | no | CB-02, SEN-03 | — |
| C14 | `DEFAULT_PASSENGER_KG` | `75.0` → `80.0` | [diff](../evidence/D1-mutation-C14.txt) | 671 passed | **yes** | D-07 | [F-64](../findings/F-64-constants-no-test-pins.md) |
| C15 | `DEFAULT_R` | `3` → `4` | [diff](../evidence/D1-mutation-C15.txt) | 2 failed | no | DC-03 | — |
| C16 | `DEFAULT_W` | `5` → `6` | [diff](../evidence/D1-mutation-C16.txt) | 2 failed | no | DC-03 | — |
| C17 | `DELAY_CAP_S` | `10.0` → `11.0` | [diff](../evidence/D1-mutation-C17.txt) | 4 failed | no | DC-04, NFR-02 | — |
| C18 | `DELAY_CAP_S` | `10.0` → `9.0` | [diff](../evidence/D1-mutation-C18.txt) | 2 failed | no | DC-04, NFR-02 | — |
| C19 | `AGE_LIMIT_S` | `60.0` → `600.0` | [diff](../evidence/D1-mutation-C19.txt) | 671 passed | **yes** | DC-06, NFR-03 | [F-60](../findings/F-60-age-limit-has-no-effect.md) |
| C20 | `AGE_LIMIT_S` | `60.0` → `0.0` | [diff](../evidence/D1-mutation-C20.txt) | 671 passed | **yes** | DC-06, NFR-03 | [F-60](../findings/F-60-age-limit-has-no-effect.md) |
| C21 | `ACK_TIMEOUT_S` | `2.0` → `3.0` | [diff](../evidence/D1-mutation-C21.txt) | 671 passed | **yes** | REQ-04, D-10 | [F-64](../findings/F-64-constants-no-test-pins.md) |
| C22 | `ACK_TIMEOUT_S` | `2.0` → `20.0` | [diff](../evidence/D1-mutation-C22.txt) | 1 failed | no | REQ-04, D-10 | — |
| C23 | `TELEMETRY_HEARTBEAT_S` | `1.0` → `2.0` | [diff](../evidence/D1-mutation-C23.txt) | 3 failed | no | SEN-01, D-11 | — |
| C24 | `TELEMETRY_STALE_S` | `3.0` → `4.0` | [diff](../evidence/D1-mutation-C24.txt) | 1 failed | no | DC-02, D-11 | — |
| C25 | `TELEMETRY_STALE_S` | `3.0` → `30.0` | [diff](../evidence/D1-mutation-C25.txt) | 3 failed | no | DC-02, D-11 | — |
| C26 | `DEFAULT_DELIVERY_DELAY_S` | `0.0` → `0.1` | [diff](../evidence/D1-mutation-C26.txt) | 99 failed, 2 errors | no | D-06 | — |
| C27 | `MEDICAL_CAPABLE` | `frozenset({"P1", "P2", "P3", "P4"})` → `frozenset({"P1", "P2", "P3"})` | [diff](../evidence/D1-mutation-C27.txt) | 6 failed | no | MED-01, D-20 | — |
| C28 | `MEDICAL_CAPABLE` | `frozenset({"P1", "P2", "P3", "P4"})` → `frozenset({"P1", "P2", "P3", "P4", "G1"})` | [diff](../evidence/D1-mutation-C28.txt) | 16 failed, 2 errors | no | MED-01, D-20 | — |
| C29 | `FREIGHT_CAPABLE` | `frozenset({"G1", "P1", "P2", "P3", "P4"})` → `frozenset({"G1", "P1"})` | [diff](../evidence/D1-mutation-C29.txt) | 1 failed | no | FRT-01, D-21 | — |
| C30 | `FREIGHT_FIRST_CHOICE` | `"G1"` → `"P1"` | [diff](../evidence/D1-mutation-C30.txt) | 5 failed | no | 4.5, D-21 | — |
| C31 | `FREIGHT_MAX_KG` | `MAX_LOAD_KG` → `2000.0` | [diff](../evidence/D1-mutation-C31.txt) | 2 failed | no | FRT-01, D-54 | — |
| C32 | `LAMBDA` | `0.5` → `1.0` | [diff](../evidence/D1-mutation-C32.txt) | 1 failed | no | OPT-04, D-32 | — |
| C33 | `MU_S` | `100.0` → `10.0` | [diff](../evidence/D1-mutation-C33.txt) | 1 failed | no | OPT-04, D-32 | — |
| C34 | `R_DOMAIN` | `(1, 2, 3, 4, 5)` → `(1, 2, 3, 4)` | [diff](../evidence/D1-mutation-C34.txt) | 5 failed | no | OPT-02, D-33 | — |
| C35 | `HOLDOUT_SEEDS` | `(101, 102, 103, 104, 105)` → `(1, 2, 3, 4, 5)` | [diff](../evidence/D1-mutation-C35.txt) | 1 failed | no | OPT-05, D-34 | — |
| C36 | `DRAIN_S` | `300.0` → `30.0` | [diff](../evidence/D1-mutation-C36.txt) | 671 passed | **yes** | NFR-04, D-31 | [F-64](../findings/F-64-constants-no-test-pins.md) |
| C37 | `SATSA_MAX_EVALS` | `30` → `55` | [diff](../evidence/D1-mutation-C37.txt) | 671 passed | **yes** | OPT-03, D-35 | [F-64](../findings/F-64-constants-no-test-pins.md) |
| C38 | `TRAFFIC_MEAN_INTERVAL_S` | `12.0` → `20.0` | [diff](../evidence/D1-mutation-C38.txt) | 1 failed | no | OPT-04, D-64 | — |
| C39 | `WEAR_MONTH_S` | `30 * 24 * 3600.0` → `24 * 3600.0` | [diff](../evidence/D1-mutation-C39.txt) | 671 passed | **yes** | Wear NFR, D-76 | [F-64](../findings/F-64-constants-no-test-pins.md) |
| C40 | `WEAR_RESET_MONTHS` | `6` → `12` | [diff](../evidence/D1-mutation-C40.txt) | 1 failed | no | Wear NFR, D-76 | — |
| C41 | `WEAR_MONTH_LIMIT` | `0.05` → `0.10` | [diff](../evidence/D1-mutation-C41.txt) | 1 failed | no | Wear NFR, D-76 | — |
| C42 | `WEAR_PENALTY_S_PER_FLOOR` | `0.2` → `0.1` | [diff](../evidence/D1-mutation-C42.txt) | 1 failed | no | Wear NFR, D-78 | — |
| C43 | `WEAR_MAX_PENALTY_S` | `8.0` → `30.0` | [diff](../evidence/D1-mutation-C43.txt) | 1 failed | no | Wear NFR, D-78 | — |

## G — guards and rules
*Rule* is what the changed line enforces; the exact change is in the linked diff.

| # | File | Rule | Diff | Suite result | Survived? | Requirement | Finding |
|---|---|---|---|---|---|---|---|
| G01 | `cabin/cabin.py` | no motion in FAULT_HOLD | [diff](../evidence/D1-mutation-G01.txt) | 24 failed | no | EMG-02, SAF-01 | — |
| G02 | `cabin/cabin.py` | motion only with doors confirmed locked | [diff](../evidence/D1-mutation-G02.txt) | 671 passed | **yes** | SAF-01, MOVE-02 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G03 | `cabin/cabin.py` | motion only with valid position and load readings | [diff](../evidence/D1-mutation-G03.txt) | 671 passed | **yes** | MOVE-02, SEN-02 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G04 | `cabin/cabin.py` | refuse to initiate motion above MAX_LOAD | [diff](../evidence/D1-mutation-G04.txt) | 671 passed | **yes** | CB-02, SEN-03 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G05 | `cabin/cabin.py` | no motion with a motion-inhibiting fault | [diff](../evidence/D1-mutation-G05.txt) | 671 passed | **yes** | MOVE-02, SAF-01 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G06 | `cabin/cabin.py` | no normal door opening during FAULT_HOLD | [diff](../evidence/D1-mutation-G06.txt) | 671 passed | **yes** | DOOR-05, EMG-02 | [F-65](../findings/F-65-rules-without-a-test.md) |
| G07 | `cabin/cabin.py` | doors open only stationary in the landing door zone | [diff](../evidence/D1-mutation-G07.txt) | 26 failed | no | DOOR-02, SAF-02 | — |
| G08 | `cabin/cabin.py` | on overload, hold doors and motion | [diff](../evidence/D1-mutation-G08.txt) | 4 failed, 2 errors | no | CB-05 | — |
| G09 | `cabin/cabin.py` | return to AUTO only after ALL readiness checks pass | [diff](../evidence/D1-mutation-G09.txt) | 1 failed | no | EMG-04 | — |
| G10 | `cabin/cabin.py` | handoff needs onboard passenger count equal to zero | [diff](../evidence/D1-mutation-G10.txt) | 1 failed | no | SEN-05 | — |
| G11 | `cabin/cabin.py` | a bad position / door-zone reading is no proof of a safe handoff | [diff](../evidence/D1-mutation-G11.txt) | 671 passed | **yes** | SEN-02, SEN-05 | [F-65](../findings/F-65-rules-without-a-test.md) |
| G12 | `cabin/cabin.py` | the Cabin load check must pass before the direct leg | [diff](../evidence/D1-mutation-G12.txt) | 1 failed | no | FRT-03 | — |
| G13 | `cabin/proposal.py` | a stale route version is NACKed | [diff](../evidence/D1-mutation-G13.txt) | 2 failed | no | CB-01, SIM-06 | — |
| G14 | `cabin/proposal.py` | NACK with an invalid position (reason POSITION_INVALID) | [diff](../evidence/D1-mutation-G14.txt) | 2 failed | no | CB-01, SEN-02 | — |
| G15 | `cabin/proposal.py` | a route is accepted only if the door/lock state is valid | [diff](../evidence/D1-mutation-G15.txt) | 1 failed | no | CB-01 | — |
| G16 | `cabin/proposal.py` | no other work during an exclusive mission leg | [diff](../evidence/D1-mutation-G16.txt) | 2 failed | no | MED-05, FRT-03 | — |
| G17 | `cabin/proposal.py` | at exactly 900 kg new ordinary pickups are already bypassed | [diff](../evidence/D1-mutation-G17.txt) | 3 failed | no | CB-02, SEN-03 | — |
| G18 | `cabin/proposal.py` | accepted onboard destinations stay committed | [diff](../evidence/D1-mutation-G18.txt) | 3 failed | no | CB-03 | — |
| G19 | `dispatch/controller.py` | a call aged >= 60 s is evaluated ahead of ordinary new work | [diff](../evidence/D1-mutation-G19.txt) | 671 passed | **yes** | DC-06 | [F-60](../findings/F-60-age-limit-has-no-effect.md) |
| G20 | `dispatch/controller.py` | a call aged >= 60 s goes first (here it goes LAST) | [diff](../evidence/D1-mutation-G20.txt) | 1 failed | no | DC-06 | — |
| G21 | `dispatch/controller.py` | reference ETAs are fixed at commitment, never reset | [diff](../evidence/D1-mutation-G21.txt) | 2 failed | no | DC-04 | — |
| G22 | `dispatch/planning.py` | reject an insertion that adds more than 10 s | [diff](../evidence/D1-mutation-G22.txt) | 3 failed | no | DC-04, NFR-02 | — |
| G23 | `dispatch/controller.py` | MEDICAL comes before new freight work | [diff](../evidence/D1-mutation-G23.txt) | 1 failed | no | MED-01, 5.5 | — |
| G24 | `dispatch/controller.py` | confirm only after the Cabin ACKs the accepted route version | [diff](../evidence/D1-mutation-G24.txt) | 2 failed | no | REQ-03 | — |
| G25 | `dispatch/controller.py` | on a missing ACK hold the reservation until reconciliation | [diff](../evidence/D1-mutation-G25.txt) | 3 failed | no | SAF-04, REQ-04 | — |
| G26 | `dispatch/controller.py` | fire input suspends ordinary planning | [diff](../evidence/D1-mutation-G26.txt) | 671 passed | **yes** | 7.6, D-24 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G27 | `dispatch/controller.py` | after a NACK try the next eligible car, not the same one again | [diff](../evidence/D1-mutation-G27.txt) | 5 failed | no | REQ-04 | — |
| G28 | `dispatch/missions.py` | stale cars are excluded from missions | [diff](../evidence/D1-mutation-G28.txt) | 1 failed | no | MED-01 | — |
| G29 | `dispatch/missions.py` | incompatible cars are excluded | [diff](../evidence/D1-mutation-G29.txt) | 1 failed | no | MED-01 | — |
| G30 | `dispatch/controller.py` | a car reserved for a mission gets no ordinary work | [diff](../evidence/D1-mutation-G30.txt) | 671 passed | **yes** | MED-05, FRT-03 | [F-65](../findings/F-65-rules-without-a-test.md) (no gap) |
| G31 | `control_center/permissions.py` | only a supervisor authorizes the return to AUTO | [diff](../evidence/D1-mutation-G31.txt) | 671 passed | **yes** | CC-04, EMG-04 | [F-65](../findings/F-65-rules-without-a-test.md) |
| G32 | `control_center/center.py` | recovery applies to a held car only | [diff](../evidence/D1-mutation-G32.txt) | 3 failed | no | CC-04 | — |
| G33 | `simulation/bus.py` | same-time events are ordered by fixed priority category | [diff](../evidence/D1-mutation-G33.txt) | 3 failed | no | SIM-04 | — |
| G34 | `cabin/cabin.py` | no motion while unlocked or with an invalid sensor (all three overlapping checks) | [diff](../evidence/D1-mutation-G34.txt) | 38 failed | no | SAF-01, MOVE-02, SEN-02 | — |

## T — code behind narrow tests
| # | File | Rule | Diff | Suite result | Survived? | Requirement | Finding |
|---|---|---|---|---|---|---|---|
| T01 | `optimization/report.py` | runs record optimizer seeds, objective parameters and scenario IDs | [diff](../evidence/D1-mutation-T01.txt) | 671 passed | **yes** | NFR-06, LOG-04 | [F-61](../findings/F-61-approval-never-recorded.md) |
| T02 | `optimization/report.py` | runs record fitness values and invalid candidates | [diff](../evidence/D1-mutation-T02.txt) | 671 passed | **yes** | NFR-06, LOG-04 | [F-61](../findings/F-61-approval-never-recorded.md) |
| T03 | `web/app.js` | the hall panel distinguishes a pending call from an assigned call | [diff](../evidence/D1-mutation-T03.txt) | 671 passed | **yes** | UI-02 | [F-63](../findings/F-63-ui-requirements-untested.md) |
| T04 | `web/app.js` | the indicator goes out only after verified service | [diff](../evidence/D1-mutation-T04.txt) | 671 passed | **yes** | UI-02 | [F-63](../findings/F-63-ui-requirements-untested.md) |
| T05 | `simulation/metrics.py` | record the P95 Hall Call pickup wait | [diff](../evidence/D1-mutation-T05.txt) | 671 passed | **yes** | LOG-03, NFR-03 | [F-62](../findings/F-62-log-metrics-values-unchecked.md) |
| T06 | `simulation/metrics.py` | measure the maximum observed pickup wait | [diff](../evidence/D1-mutation-T06.txt) | 671 passed | **yes** | NFR-03 | [F-62](../findings/F-62-log-metrics-values-unchecked.md) |
| T07 | `optimization/metrics.py` | record the medical pickup time | [diff](../evidence/D1-mutation-T07.txt) | 671 passed | **yes** | LOG-03 | [F-62](../findings/F-62-log-metrics-values-unchecked.md) |
| T08 | `optimization/metrics.py` | record the freight mission completion time | [diff](../evidence/D1-mutation-T08.txt) | 671 passed | **yes** | LOG-03 | [F-62](../findings/F-62-log-metrics-values-unchecked.md) |
| T09 | `cabin/cabin.py` | publish the door-zone reading | [diff](../evidence/D1-mutation-T09.txt) | 671 passed | **yes** | SEN-01, DOOR-02 | [F-65](../findings/F-65-rules-without-a-test.md) |
| T10 | `dispatch/controller.py` | equal ETAs: the car with fewest committed stops, then car ID | [diff](../evidence/D1-mutation-T10.txt) | 671 passed | **yes** | DC-05, D-13 | [F-65](../findings/F-65-rules-without-a-test.md) |
| T11 | `dispatch/controller.py` | prefer the earliest feasible pickup ETA | [diff](../evidence/D1-mutation-T11.txt) | 4 failed, 2 errors | no | DC-05 | — |
| T12 | `simulation/metrics.py` | a route beyond the cumulative DELAY_CAP invalidates the run | [diff](../evidence/D1-mutation-T12.txt) | 1 failed | no | OPT-04, D-63 | — |
| T13 | `app/modules.py` | auto uses the fake when the real package is missing, and says so | [diff](../evidence/D1-mutation-T13.txt) | 671 passed | **yes** | D-60 | [F-66](../findings/F-66-test-without-assertion.md) |
