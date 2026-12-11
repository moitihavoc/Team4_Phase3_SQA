# F-41 — Two finite weights sum to infinity; GET /snapshot answers 500 and the UI stream stops rendering

| Field | Value |
|---|---|
| Requirement | Claim in `api/commands.py` docstring: non-finite numbers are refused because they "would poison module state and make the snapshot invalid JSON". SRS UI-01 / UI-05 (fleet view and console show the cars and session state). |
| Location | `cabin/cabin.py:654` and `:227` (unbounded sum reaches `inf`); `api/app.py:96` (`get_snapshot`: `JSONResponse` refuses `inf` → 500); `api/app.py:120` (`ws.send_json` emits `Infinity`); the guard in `api/commands.py:46` (`_finite_float`) only sees single literals |
| Severity | **Medium** — rubric: a claim in Team 3's code is not supported, and recovery needs a reset. |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |
| Derivation | Probe script and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Phuc. Expected result drafted with Claude Code from the cited SRS sentences before the run (`qa/probes/api/EXPECTED.md`); **review by Phuc pending** |
| Team 3 verdict | Not sent yet |

## Summary
The API refuses NaN and Infinity literals to protect module state, but it accepts large finite weights. Two passengers of 1e308 kg make the cabin's load infinite; from then on GET /snapshot answers 500 and the live stream sends text the browser cannot parse, so the control room stops updating for everyone until the simulation is reset.

## Steps
```bash
python qa/probes/api/f41_infinite_load.py
```
Two `/passenger/board` requests into P2 with `weight_kg: 1e308` (finite, so the NaN/Infinity guard lets them through).

## Input
Scenario AT-01. t=1 s: `POST /door` (PASSENGER, P2, open). t=3 s: two `POST /passenger/board {"role":"OPERATOR","car_id":"P2","passenger_id":"HEAVY-1"|"HEAVY-2","weight_kg":1e308}`. Then `GET /snapshot`, one `/ws` push, and `GET /snapshot` again 30 s later.

## Expected
> `api/commands.py`: NaN / Infinity are refused so that module state is never poisoned and the snapshot stays valid JSON.

GET /snapshot keeps answering 200 with standard JSON after any accepted input.

## Actual
- Both requests: `200 ok: true`. P2's modeled `load_kg` becomes `inf`.
- `GET /snapshot` → **HTTP 500** ("Out of range float values are not JSON compliant: inf"), and still 500 thirty simulated seconds later.
- `/ws` keeps pushing, but the text contains the token `Infinity`; the UI parses it with `JSON.parse` (`web/app.js:153`), which throws, so the control room stops updating for every client until `/sim/reset`.
- Live server with Team 3's pinned packages (`python -m app`): uvicorn has no WebSocket library, so the UI polls `GET /snapshot` instead (`web/app.js:174-186`). Every poll gets 500, the header shows "Server not reachable" and the clock stays frozen at t = 3.1 s while the simulation keeps running (screenshot). The effect is the same: the control room stops updating until `/sim/reset`.

## Evidence
- `qa/evidence/F-41-infinite-load.txt`
- `qa/evidence/F-41-ui-frozen.jpg` (live UI), `qa/evidence/F-41-F-43-screenshots.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
