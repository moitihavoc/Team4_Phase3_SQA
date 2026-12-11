# F-43 — /door is accepted for any car from any client; a remote request holds a serving car for a minute

| Field | Value |
|---|---|
| Requirement | `PROJECT_PLAN.md` "REST commands" table: `/door` — who may call: "passenger in that car". SRS DOOR-03 (OPEN lasts the dwell "unless a **permitted** request extends that interval"). |
| Location | `contracts/ui.py:249` (`/door` gated on the PASSENGER role only) and `contracts/messages.py:185` (`DoorRequest` carries no passenger, so the API cannot check who is in the car) |
| Severity | **Medium** — rubric: a claim in Team 3's documents is not supported by the code, with a service impact (AT-01's passenger is not delivered before the scenario ends). |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |
| Derivation | Probe script and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Phuc. Expected result drafted with Claude Code from the cited SRS sentences before the run (`qa/probes/api/EXPECTED.md`); **review by Phuc pending** |
| Team 3 verdict | Not sent yet |

## Summary
Team 3's plan says only a passenger in the car may use /door, but any client that writes the PASSENGER role can open or hold the doors of any car, even an empty one. Repeating the request from outside the car kept AT-01's car at its pickup floor for about a minute and its passenger was not delivered.

## Steps
```bash
python qa/probes/api/f43_door_any_car.py
```

## Input
Run 1, scenario AT-01: t=1 s `POST /door {"role":"PASSENGER","car_id":"P2","open":true}` (P2 empty). Run 2, AT-01: `POST /door {"role":"PASSENGER","car_id":"P1","open":true}` every 3 s from t=10 to t=70, compared with AT-01 without extra requests.

## Expected
> PROJECT_PLAN REST table: `/door` is for the "passenger in that car".

A `/door` request for an empty car is refused; a client outside a car cannot keep it at a landing.

## Actual
- P2 is empty (0 passengers, door CLOSED). `/door` `{"role": "PASSENGER", "car_id": "P2", "open": true}` → `200`; P2 runs DOOR_OPENING at 1.0 s and DOOR_OPENED at 2.0 s. `DoorRequest` has no passenger field, so the API cannot check who sent it (`contracts/ui.py:249` gates on the role only).
- AT-01 impact: without extra requests P1 leaves floor 27 at 14 s and serves destination 5 at 58.0 s (the oracle). With a remote `/door open=true` on P1 every 3 s from t=10 to t=70, P1 stays at floor 27 until about 75 s, and the destination is **not served before the scenario ends (80 s)**.

## Evidence
- `qa/evidence/F-43-door-any-car.txt`
- `qa/evidence/F-43-fleet-view-P1-held.jpg` (live UI at t = 46.1 s), `qa/evidence/F-41-F-43-screenshots.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
