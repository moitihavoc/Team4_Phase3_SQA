# F-20 — With every passenger car out of service, a Hall Call waits with no no-eligible-car report

| Field | Value |
|---|---|
| Requirement | SRS CC-02: "Report no-eligible-car conditions explicitly rather than showing false assignment success." Also SIM-05 (report PENDING when no route is feasible) and Team 3's own contract, which defines `AlertKind.NO_ELIGIBLE_CAR` for this case. |
| Location | `dispatch/controller.py:467` (`_plan`: `if choices:` has no `else`, so a call with no eligible car stays PENDING and nothing is sent); `contracts/enums.py:172` (`AlertKind.NO_ELIGIBLE_CAR` is defined but raised nowhere: `grep -rn NO_ELIGIBLE_CAR` finds only the enum). For comparison, missions do report it: `dispatch/controller.py:529-537` (UNAVAILABLE) → `control_center/center.py:231-234` (UNAVAILABLE alert). |
| Severity | **Medium**. Rubric: the requirement is partly met. The call shows as PENDING in the snapshot and as an outlined arrow in the hall view (`web/app.js:249-252`), so there is no false success. But the operator gets no explicit report or alert while every passenger car is held and the call waits. |
| Environment | commit `b05f50b` (nothing outside `qa/` changed), Python 3.12.3, Linux 7.0 |
| Workstream / owner | WS-B / Hien |
| Checked by | _Phuc, pending_ |
| Derivation | Scenario chosen manually from the WS-B plan ("all four passenger cars faulted at once"). The probe and the expected result were generated with Claude Code (Claude Opus 5.5) in a session driven by Hien, from the cited SRS sentences. The expectation was committed before the first run (commit `a2476e9`); review by Hien pending. |
| Team 3 verdict | Not sent yet |

## Summary
If all four passenger cars are in FAULT_HOLD, a new Hall Call is accepted and then just waits as PENDING. Dispatch never tells Control Center that no car can take it, and no alert appears. Team 3 has an alert kind for exactly this case (`NO_ELIGIBLE_CAR`), but nothing ever sends it. A MEDICAL mission in the same situation does get an UNAVAILABLE alert.

## Steps
```bash
python qa/probes/scenarios/B05_all_passenger_cars_faulted.py
```

## Input
- Fleet: P1-P4 idle at floors 5, 10, 15 and 20; G1 at floor 1.
- t=1: `FaultInjected(MOTION_SERIOUS)` on P1, P2, P3 and P4.
- t=5: `HallCallPressed(10, UP)`.
- t=40: `FaultCleared(P2)`. t=41: `RecoveryRequest(P2, SUPERVISOR)`.
- Snapshot taken at t=39, then the run continues to t=120.

## Expected
> CC-02: no-eligible-car conditions are reported explicitly.

- At t=39 the operator has an explicit report (an alert) that 10/UP has no eligible car.
- Everything else as the SRS says: a FAULT alert for each car, the call PENDING with no owner, G1 does not take it, and after recovery P2 serves it with created_at kept at 5.

## Actual
- At t=39: call `HC-0001 10/UP PENDING owner None created 5`. The only alerts are the four `FAULT` alerts (t=1). No `NO_ELIGIBLE_CAR` alert, and no other message about the call.
- The rest matches the SRS (9 of 10 checks pass): P2 returns to AUTO after recovery and serves 10/UP, `created_at` stays 5 (EMG-03), G1 never serves it, P1, P3 and P4 stay held.
- Same log sha256 on a re-run (`B05` output).

## Evidence
- `qa/evidence/F-20-no-eligible-car.txt` (probe output)
- `qa/evidence/B-05-log.jsonl` (full event log)

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
