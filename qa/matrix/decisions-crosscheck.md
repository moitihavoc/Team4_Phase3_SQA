# A-4 — Team 3 `DECISIONS.md` (D-01 … D-79) against SRS v1.1

Owner: Felix. Question for every row: does this decision change **observable behaviour** against the SRS?
Most rows only fill numbers the SRS leaves open; those are listed once at the end. Numbering has gaps
in their file (D-38, D-39, D-42 … D-49 do not exist).

## Decisions that move behaviour away from the SRS or from their own claims

| D-xx | Their decision | SRS / claim it touches | Our verdict | Finding |
|---|---|---|---|---|
| D-78 (Proposed) | Wear penalty up to 8 s added to a worn car's pickup ETA | DC-05 "earliest feasible pickup ETA" | **Deviation**, on by default although only *Proposed*. Bounded (≤ 8 s) and motivated by Steve's e-mail: a conflict the customer has to settle | F-02 |
| D-76 | Monthly wear limit relaxed from 2 % to 5 % "to be confirmed with Steve" | Not in the SRS: Steve's wear e-mail (change request) | **Deviation from the change request**, not from the SRS. Owned by WS-E (Giap, E-3) | Giap F-8x |
| D-75 (open point) | Car back from maintenance is compared again without compensation; their own table shows 25.55 % and three failed months | Wear e-mail | **Unresolved**; their measurement shows the requirement failing. WS-E (Giap) | Giap F-8x |
| D-73 | G1 left out of the wear comparison | Wear e-mail says "all units" | **Narrower than the e-mail**; reasonable but unconfirmed. WS-E | Giap |
| D-23, D-53 | Role chosen in the UI, "No passwords"; API checks the role from the body | FRT-01 "Authenticate staff", 2.3, 5.3, 7.1 | **Deviation**: authentication not implemented, only role labels | F-42 (our F-04 is its duplicate) |
| D-09 | `MaintenanceSet(on=False)` records the work as done; AUTO still needs `RecoveryApproved` | EMG-04 readiness checks | **Code does not follow the decision**: AUTO on approval alone, even with a fault active | F-03 |
| (no row) | Door opening checks only the internal landing position | DOOR-02, SAF-02, SEN-02 | **Silent deviation** (not in DECISIONS.md) | F-01 |
| (no row) | AGE_LIMIT ordering is redundant with `created_at` ordering | DC-06, NFR-03 | Behaviour holds, constant is dead; silent | F-05 |
| D-24 | Fire recall minimal: stop new ordinary work, cars finish current leg, FIRE alert | 7.6 "Apply configured simulated fire response" | Allowed: the SRS leaves the response configurable. Note for Hien's fire scenarios | — |
| D-50 | R/W only restrict a car that already holds same-direction hall pickups | DC-03 | Interpretation, defensible (DC-03 is about cohorts of hall calls); a passing car with only destinations can take any call ahead | — |
| D-63 | A delay violation is judged on the modeled ETA of the ACKed route, not on observed lateness | DC-04, NFR-02 | Interpretation, defensible; observed lateness is reported but not judged. Say so in the Q&A if asked why `delay_violations = 0` | — |
| D-20 | G1 may never serve MEDICAL | 2.6 / App. B: building configures it | Allowed (configuration) | — |
| D-21, D-54 | Any P-car may carry freight; no per-car material restrictions | 2.6 "building configures which cabins may carry the specified material" | Allowed, but the configuration hook the SRS describes is absent | — |
| D-40, D-41 | In-process transport only; reference feasibility script not available | 3.4, 6.3 | Allowed (3.4 permits in-process; 6.6 says gRPC is not built) | — |
| D-77, D-79 (Proposed) | Trip counter in telemetry; monthly check in metrics | Wear e-mail | Additions, no SRS conflict. Status still *Proposed* | — |

## Decisions that only fill gaps (no behaviour against the SRS)

D-01 – D-08, D-10 – D-19, D-22, D-25 – D-37, D-51, D-52, D-55 – D-62, D-64 – D-70, D-71, D-72, D-74 (superseded by D-76).
Each was read against the SRS section it cites; values are consistent with it (e.g. D-03 reproduces the AT-01 oracle,
D-10/D-11 give the timeouts 3.4 / 7.5 leave open, D-62 implements EMG-05 for a car that breaks down mid-mission).

## For the other streams

- **Phuc (C-1):** the SRS has no SEC IDs. The rows to cite are FRT-01, CC-01, 2.3, 5.3 and the 7.1 authority table. Settled: F-42 is the report entry, our F-04 is marked its duplicate.
- **Giap (E-3, E-4):** the wear numbers (2 % / 5 %, D-75, D-76) are *not* in SRS v1.1; cite Steve's e-mail and DECISIONS.md, not an SRS ID. Of the three "deferred by design" items, real authentication is required by the SRS (F-42); gRPC is not (3.4, 6.6); real fire procedures are out of scope (3.2, 7.6 "configured simulated").
- **Hien (B):** D-24 is the fire behaviour to test against; D-56 is how virtual passengers board and re-press.
