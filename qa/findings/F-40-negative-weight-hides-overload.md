# F-40 — A negative passenger weight hides an overload: the car departs with 1120 kg aboard

| Field | Value |
|---|---|
| Requirement | SRS 7.5 ("invalid readings must block or defer an operation. They must never be silently turned into a safe value"; load row: "block departure above MAX_LOAD"); SEN-03; CB-02; SEN-06 |
| Location | `cabin/cabin.py:654` (`_on_board`: `self.onboard[pid] = msg.weight_kg`, no range check) and `cabin/cabin.py:227` (`load_kg` is a plain sum); the API checks only the JSON type (`api/commands.py:139` `_check_plain`) |
| Severity | **Critical** — rubric: a safety rule is breached. A car with 14 passengers (1120 kg) leaves the landing and travels 13 floors because one invalid reading (−1000 kg) was accepted and added to the load. (Team 3 may argue the *modeled* load, 120 kg, is under MAX_LOAD; 7.5 and SEN-06 forbid exactly that reasoning.) |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |
| Derivation | Probe script and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Phuc. Expected result drafted with Claude Code from the cited SRS sentences before the run (`qa/probes/api/EXPECTED.md`); **review by Phuc pending** |
| Team 3 verdict | Not sent yet |

## Summary
The simulator accepts any number as a passenger's weight, including negative ones, and adds it to the cabin's load. One boarding of −1000 kg makes 14 passengers (1120 kg) read as 120 kg, so the car leaves the landing and travels although its real load is above MAX_LOAD. The SRS says an invalid reading must never be silently turned into a safe value.

## Steps
```bash
python qa/probes/api/f40_negative_weight.py
```
AT-01, car P2 empty at floor 1: `/door` opens it, 14 passengers of 80 kg board via `/passenger/board`,
one presses floor 20. The script runs this three times; the only difference is one extra boarding
sent first: none / `GHOST` with `weight_kg: -1000` / `GHOST` with `weight_kg: 0`.

## Input
Scenario AT-01, fleet as scripted (P2 empty at floor 1). t=1 s: `POST /door {"role":"PASSENGER","car_id":"P2","open":true}`. t=3 s: `POST /passenger/board {"role":"OPERATOR","car_id":"P2","passenger_id":"GHOST","weight_kg":-1000}` (run 2; 0 in run 3; omitted in run 1), then 14 × `POST /passenger/board` with `weight_kg: 80` (`R00`..`R13`). t=3.5 s: `POST /destination {"role":"PASSENGER","car_id":"P2","passenger_id":"R00","floor":20}`. Observed at t=33.5 s.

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

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
