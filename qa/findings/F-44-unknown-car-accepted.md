# F-44 — car_id is never validated: commands for cars that do not exist answer ok, and an anonymous alarm for "P9" reaches the operator

| Field | Value |
|---|---|
| Requirement | SRS 7.7 (passenger input: "validate and store as a single canonical event"); SEN-01 (readings tied to a unique car_id); Team 3's own rule for hall calls (`api/commands.py` `hall_call_problem`, UI-02): a request that can never be served must not be shown as accepted. |
| Severity | **Medium** — rubric: wrong behaviour at an edge. No safety effect; operator-facing noise and an unbounded payload from a request that needs no role. |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |

## Steps
```bash
python qa/probes/api/f44_unknown_car.py
```

## Expected
A car command for `"P9"`, `""` or `"p1"` is refused with a reason; no operator alert is raised for a car that does not exist; a destination outside 1..40 is not answered "ok".

## Actual
- `/alarm`, `/door`, `/destination`, `/passenger/board`, `/fault`, `/maintenance`, `/recovery` with `car_id` `"P9"`, `""` or `"p1"` all answer **`200 ok: true`**; except for `/alarm` the message is then delivered nowhere.
- `/alarm` (open to anyone, no role) for `"P9"` creates an unacknowledged **ALARM alert "in P9"** in the Control Center.
- Five anonymous `/alarm` requests with a 2 MB `car_id` grow the snapshot from 2,245 bytes to **20,974,529 bytes**, which is pushed to every `/ws` client after every processed timestamp. There is no limit on body or string size.
- `/destination` with floor 0, 41 or −3 → `200 ok: true`; the Cabin rejects it later (FLOOR_OUT_OF_RANGE) only in the event log. The API already refuses impossible *hall calls* at once for exactly this reason (`hall_call_problem`).

## Evidence
- `qa/evidence/F-44-unknown-car.txt`
