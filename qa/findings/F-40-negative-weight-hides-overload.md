# F-40 — A negative passenger weight hides an overload: the car departs with 1120 kg aboard

| Field | Value |
|---|---|
| Requirement | SRS 7.5 ("invalid readings must block or defer an operation. They must never be silently turned into a safe value"; load row: "block departure above MAX_LOAD"); SEN-03; CB-02; SEN-06 |
| Severity | **Critical** — rubric: a safety rule is breached. A car with 14 passengers (1120 kg) leaves the landing and travels 13 floors because one invalid reading (−1000 kg) was accepted and added to the load. (Team 3 may argue the *modeled* load, 120 kg, is under MAX_LOAD; 7.5 and SEN-06 forbid exactly that reasoning.) |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |

## Steps
```bash
python qa/probes/api/f40_negative_weight.py
```
AT-01, car P2 empty at floor 1: `/door` opens it, 14 passengers of 80 kg board via `/passenger/board`,
one presses floor 20. The script runs this three times; the only difference is one extra boarding
sent first: none / `GHOST` with `weight_kg: -1000` / `GHOST` with `weight_kg: 0`.

## Expected
> SRS 7.5: invalid readings "must never be silently turned into a safe value"; load/overload:
> "block departure above MAX_LOAD". SEN-03: refuse to initiate motion when load exceeds 1000 kg.
> SEN-06: conflicting passenger-count and load observations are not resolved by a low load reading.

P2 stays in OVERLOAD_HOLD at floor 1 in all three runs; the −1000 kg reading is refused.

## Actual
| Run | Ghost reply | t | P2 position | mode | door | passengers | modeled load |
|---|---|---|---|---|---|---|---|
| no ghost | — | 33.5 | 1.0 | OVERLOAD_HOLD | OPEN | 14 | 1120 kg |
| ghost −1000 kg | `200 ok: true` | 33.5 | **14.0** | **AUTO** | CLOSED | 15 | **120 kg** |
| ghost 0 kg | `200 ok: true` | 33.5 | 1.0 | OVERLOAD_HOLD | OPEN | 15 | 1120 kg |

Neither the API (`api/commands.py` checks only the JSON type) nor the Cabin
(`cabin/cabin.py` `_on_board`: `self.onboard[pid] = msg.weight_kg`) checks the range, and
`load_kg` is a plain sum (`cabin/cabin.py:227`). By code reading, `/mission/confirm` has the
same gap (`cargo_kg = msg.weight_kg`, `cabin/cabin.py:805`); not reproduced separately.

## Evidence
- `qa/evidence/F-40-negative-weight.txt`
