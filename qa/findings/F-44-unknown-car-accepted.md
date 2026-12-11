# F-44 — car_id is never validated: commands for cars that do not exist answer ok, and an anonymous alarm for "P9" reaches the operator

| Field | Value |
|---|---|
| Requirement | SRS 7.7 (passenger input: "validate and store as a single canonical event"); SEN-01 (readings tied to a unique car_id); Team 3's own rule for hall calls (`api/commands.py` `hall_call_problem`, UI-02): a request that can never be served must not be shown as accepted. |
| Location | `api/commands.py:118` (`build_message`: no check of `car_id`; compare `hall_call_problem`, `api/commands.py:101`, which does this for hall calls) and `app/runner.py:110` (`submit` answers ok for any message) |
| Severity | **Medium** — rubric: wrong behaviour at an edge. No safety effect; operator-facing noise and an unbounded payload from a request that needs no role. |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |
| Derivation | Probe script and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Phuc. Expected result drafted with Claude Code from the cited SRS sentences before the run (`qa/probes/api/EXPECTED.md`); **review by Phuc pending** |
| Team 3 verdict | Not sent yet |

## Summary
The API never checks that a car exists. Commands for "P9", an empty id or a lowercase "p1" are answered ok and then go nowhere, an anonymous alarm for "P9" appears as an operator alert, and very long ids inflate every snapshot. Out-of-range destination floors are also answered ok.

## Steps
```bash
python qa/probes/api/f44_unknown_car.py
```

## Input
Scenario AT-01, t=1 s. For `car_id` in `"P9"`, `""`, `"p1"`: `/alarm`, `/door`, `/destination`, `/passenger/board`, `/fault`, `/maintenance`, `/recovery` with otherwise valid bodies. Then five `POST /alarm {"car_id": <2 MB string>}`. Then `/destination` with floor 0, 41, −3 for a boarded passenger in P2.

## Expected
A car command for `"P9"`, `""` or `"p1"` is refused with a reason; no operator alert is raised for a car that does not exist; a destination outside 1..40 is not answered "ok".

## Actual
- `/alarm`, `/door`, `/destination`, `/passenger/board`, `/fault`, `/maintenance`, `/recovery` with `car_id` `"P9"`, `""` or `"p1"` all answer **`200 ok: true`**; except for `/alarm` the message is then delivered nowhere.
- `/alarm` (open to anyone, no role) for `"P9"` creates an unacknowledged **ALARM alert "in P9"** in the Control Center.
- Five anonymous `/alarm` requests with a 2 MB `car_id` grow the snapshot from 2,245 bytes to **20,974,529 bytes**, which is pushed to every `/ws` client after every processed timestamp. There is no limit on body or string size.
- `/destination` with floor 0, 41 or −3 → `200 ok: true`; the Cabin rejects it later (FLOOR_OUT_OF_RANGE) only in the event log. The API already refuses impossible *hall calls* at once for exactly this reason (`hall_call_problem`).

## Evidence
- `qa/evidence/F-44-unknown-car.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
