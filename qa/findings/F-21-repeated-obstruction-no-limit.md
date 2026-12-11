# F-21 — A door obstructed again and again holds its car and its waiting call indefinitely; the SRS sets no limit

| Field | Value |
|---|---|
| Requirement | SRS DOOR-04, SAF-02, 7.5 table ("Door obstruction: Re-open and generate alert event"), DC-04 / DC-06 (protecting waiting calls). The SRS has **no** retry limit, nudging rule or out-of-service rule for a door that keeps being obstructed, and no rule for reassigning a call whose owner is stuck at a stop. |
| Location | SRS (Team 2) §7.4 and §7.5: the rule is missing. Behaviour in the code: `cabin/cabin.py:716-720` (`_on_fault`: each OBSTRUCTION only reopens, per D-04 / D-09, with no count and no limit). In `dispatch/controller.py:429-432` (`_plan`) only PENDING calls are re-planned, so a call that a stuck car already owns is never offered to another car. |
| Severity | **Low**. Rubric: the SRS is silent, so this is a finding against Team 2's document rather than Team 3's code. The missing alert is already filed by WS-D (obstruction-alert row, `probe_obstruction_alert.py`) and is not counted again here. |
| Environment | commit `b05f50b` (nothing outside `qa/` changed), Python 3.12.3, Linux 7.0 |
| Workstream / owner | WS-B / Hien |
| Checked by | _Phuc, pending_ |
| Derivation | Scenario chosen manually from the WS-B plan ("obstruction repeated beyond the retry limit"). The probe and the expected result were generated with Claude Code (Claude Opus 5.5) in a session driven by Hien, from the cited SRS sentences. The expectation was committed before the first run (commit `a2476e9`); review by Hien pending. |
| Team 3 verdict | Not sent yet (conclusion: Needs discussion) |

## Summary
Each obstruction while the doors close sends them back to OPENING, as DOOR-04 requires. After ten obstructions in a row, P1 had held its passenger and its waiting 20/DOWN call at floor 27 for about 50 s. P2 stood idle at floor 1 the whole time, and the call was not offered to it. The call waited 68 s; P2 could have reached it in about 38 s. The operator received no alert at any point. The SRS says nothing about how many reopenings are acceptable or when a waiting call should move to another car, so this needs a decision.

## Steps
```bash
python qa/probes/scenarios/B09_obstruction_repeated.py
```

## Input
- Fleet: P1 at 27, P2 at 1; P3, P4 and G1 in MAINTENANCE.
- t=0: a passenger at 27 asks for floor 5 (`PassengerIntent`).
- t=2: `HallCallPressed(20, DOWN)`.
- Each time P1's door enters CLOSING, `FaultInjected(P1, OBSTRUCTION)` is sent, ten times in all (t = 5, 10, ..., 50).

## Expected
> DOOR-04: each obstruction during closing returns the door to OPENING; AC-009-2: no movement until closed and locked; 7.5: re-open **and generate alert event**.

- Ten DOOR_REOPENED events, no departure before the last obstruction, and at least one alert to the operator.
- What should happen to 20/DOWN is not stated by the SRS. We recorded its wait time and flag it for discussion.

## Actual
- 10 obstructions give 10 DOOR_REOPENED events. P1 leaves only after the last one and delivers the passenger at 5. This is correct (4 of 5 checks pass).
- OBSTRUCTION alerts in the snapshot: **0**. This is the same defect as the WS-D obstruction-alert finding, so it is not filed again.
- 20/DOWN stays owned by P1 throughout and is served by P1 68 s after it was pressed, while P2 was idle at floor 1 the whole time.
- Same log sha256 on a re-run.

## Evidence
- `qa/evidence/F-21-repeated-obstruction.txt` (probe output)
- `qa/evidence/B-09-log.jsonl` (full event log)

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
