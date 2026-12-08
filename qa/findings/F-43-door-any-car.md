# F-43 — /door is accepted for any car from any client; a remote request holds a serving car for a minute

| Field | Value |
|---|---|
| Requirement | `PROJECT_PLAN.md` "REST commands" table: `/door` — who may call: "passenger in that car". SRS DOOR-03 (OPEN lasts the dwell "unless a **permitted** request extends that interval"). |
| Severity | **Medium** — rubric: a claim in Team 3's documents is not supported by the code, with a service impact (AT-01's passenger is not delivered before the scenario ends). |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |

## Steps
```bash
python qa/probes/api/f43_door_any_car.py
```

## Expected
> PROJECT_PLAN REST table: `/door` is for the "passenger in that car".

A `/door` request for an empty car is refused; a client outside a car cannot keep it at a landing.

## Actual
- P2 is empty (0 passengers, door CLOSED). `/door` `{"role": "PASSENGER", "car_id": "P2", "open": true}` → `200`; P2 runs DOOR_OPENING at 1.0 s and DOOR_OPENED at 2.0 s. `DoorRequest` has no passenger field, so the API cannot check who sent it (`contracts/ui.py:249` gates on the role only).
- AT-01 impact: without extra requests P1 leaves floor 27 at 14 s and serves destination 5 at 58.0 s (the oracle). With a remote `/door open=true` on P1 every 3 s from t=10 to t=70, P1 stays at floor 27 until about 75 s, and the destination is **not served before the scenario ends (80 s)**.

## Evidence
- `qa/evidence/F-43-door-any-car.txt`
