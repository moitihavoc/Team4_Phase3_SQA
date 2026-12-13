# F-02 — The wear-leveling penalty dispatches a car with a later pickup ETA (DC-05)

| Field | Value |
|---|---|
| Requirement | DC-05, AC-005-2 (US-005); claim D-78 ("only the choice between legal routes changes") |
| Location | `dispatch/controller.py:484-493` (`Dispatch._pick`: `penalty = min(wear_cap_s, wear_gain * (trip - least))` added to the ETA, line 490); constants `contracts/config.py` `WEAR_PENALTY_S_PER_FLOOR`, `WEAR_MAX_PENALTY_S` |
| Severity | **Medium** — requirement partially met: DC-05 holds whenever trip counters are equal, and the deviation is bounded (≤ 8 s) and documented. It is a conflict between the SRS and Steve's wear e-mail that only the customer can settle; D-78 is still status *Proposed* but is on by default. |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix (related: WS-E / Giap, E-3 wear) |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing (_Felix, date_). |
| Team 3 verdict | Not sent yet (Team 3 reviews via the shared log) |

## Summary
Team 3's wear-leveling rule (D-78) adds up to 8 s to the pickup ETA of a car that has travelled more floors. A car that is up to 8 s slower can therefore win the call, so the passenger waits longer than DC-05 allows. The SRS and the customer's wear e-mail conflict here; Team 3 settled it in favour of wear (D-78, still *Proposed*) without a customer decision.

## Steps
```bash
python qa/probes/conformance/f02_wear_penalty_overrides_earliest_eta.py
```

## Input
Fleet: P1 idle at 12, P2 idle at 5. t=1.0 s: hall call 9 UP. Run A: both trip counters 0. Run B: `CabinInit(P1, trip_floors=1000)`, P2 at 0.

## Expected
> DC-05: "Prefer earliest feasible pickup ETA; use stable tie-breaking …"; AC-005-2: "the earliest feasible pickup ETA wins subject to the defined tie break."

P1 (ETA 6 s) serves 9 UP in both runs.

## Actual
Run A: P1 at t=7.0 (wait 6 s). Run B: **P2 at t=9.0 (wait 8 s)**. `dispatch/controller.py::_pick` adds `min(8 s, 0.2 s × extra floors)` to the ETA of the more-worn car (D-78), so a car up to 8 s slower wins. The only test named DC-05 (`test_DC_05_equal_eta_ties_break_by_car_id`) uses equal ETAs and zero counters.

## Evidence
- `qa/evidence/F-02-probe-output.txt`
- Team 3 `DECISIONS.md` D-78 (status Proposed), `contracts/config.py` `WEAR_PENALTY_S_PER_FLOOR`, `WEAR_MAX_PENALTY_S`

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
