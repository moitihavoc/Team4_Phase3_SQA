# F-41 — Two finite weights sum to infinity; GET /snapshot answers 500 and the UI stream stops rendering

| Field | Value |
|---|---|
| Requirement | Claim in `api/commands.py` docstring: non-finite numbers are refused because they "would poison module state and make the snapshot invalid JSON". SRS UI-01 / UI-05 (fleet view and console show the cars and session state). |
| Severity | **Medium** — rubric: a claim in Team 3's code is not supported, and recovery needs a reset. |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |

## Steps
```bash
python qa/probes/api/f41_infinite_load.py
```
Two `/passenger/board` requests into P2 with `weight_kg: 1e308` (finite, so the NaN/Infinity guard lets them through).

## Expected
> `api/commands.py`: NaN / Infinity are refused so that module state is never poisoned and the snapshot stays valid JSON.

GET /snapshot keeps answering 200 with standard JSON after any accepted input.

## Actual
- Both requests: `200 ok: true`. P2's modeled `load_kg` becomes `inf`.
- `GET /snapshot` → **HTTP 500** ("Out of range float values are not JSON compliant: inf"), and still 500 thirty simulated seconds later.
- `/ws` keeps pushing, but the text contains the token `Infinity`; the UI parses it with `JSON.parse` (`web/app.js:153`), which throws, so the control room stops updating for every client until `/sim/reset`.

## Evidence
- `qa/evidence/F-41-infinite-load.txt`
