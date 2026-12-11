# WS-C1 — Access control and input validation (Phuc)

## Scope
The HTTP layer between the browser and the simulation: who may send each command, and what the
API and modules do with malformed or out-of-range input. All 21 POST endpoints (the 20 rows of
`contracts.ui.COMMANDS` plus `/sim/speed`). Checked against SRS 2.3, 4.3 (CC-01..04), 4.5
FRT-01, 5.3, 7.1, 7.5 (SEN-03, SEN-06), 7.7, 7.9, App. B, and Team 3's own claims (D-23, D-53,
D-54, D-59, `api/app.py` and `api/commands.py` docstrings, PROJECT_PLAN REST table).
Lifecycle abuse, the WebSocket stream and the UI belong to WS-C2 (Nhan).

## Method
1. Wrote every expected result from the SRS / their claims first:
   [`qa/probes/api/EXPECTED.md`](../../probes/api/EXPECTED.md).
   **Gen AI use (Q-17):** the probes, `EXPECTED.md` and the finding write-ups were generated with
   Claude Code (Claude Opus 5.5) in sessions driven by Phuc. Each expectation cites the SRS
   sentence it comes from and was recorded before the probe ran; Phuc reviews it against the SRS.
2. Probes run Team 3's real FastAPI app in-process on their real `SimRunner` with the real
   Dispatch, Cabin and Control Center (`qa/probes/api/_harness.py`). Simulated time is advanced
   by the probe, so every run is deterministic; no server and no clock.
3. C-1 roles: `python qa/probes/api/role_matrix.py` — each endpoint × {no role, unknown role,
   disallowed role, allowed role}, checking the HTTP answer, whether anything reached the
   simulation, and `/audit`. Then `python qa/probes/api/role_claims.py` — what a client gets by
   *claiming* a role.
4. C-2 input: `python qa/probes/api/malformed_input.py` — empty body, non-object, invalid
   JSON, NaN, 1e400, wrong type, missing field, unknown enum on every endpoint, plus targeted
   checks (base-field injection, duplicate keys, nesting, speed clamp, reset seeds, size).
5. Each deviation has its own one-command reproduction `qa/probes/api/f4x_*.py`; output saved in
   `qa/evidence/`.

## Results
| Test set | Cases | Passed | Failed | Notes |
|---|---|---|---|---|
| Role matrix | 82 (21 endpoints; the 2 public ones have no wrong role) | 82 | 0 | Every missing / unknown / wrong role refused before the simulation, every 403 in `/audit` |
| Role claims | 6 (A, B, C, D, D2, E) | 2 | 4 | Self-declared roles grant MEDICAL missions and recovery (F-42); `/door` from anywhere (F-43). Pass: CC rejects BUILDING_STAFF → MEDICAL; freight material not exposed |
| Malformed sweep | 148 (every endpoint) | 147 | 1 | All refused (422/403/409 with reason) except `/optimization/run` without `method`, which defaults to SATSA (minor, not filed) |
| Targeted checks | 12 | 11 | 1 | Pass: base fields ignored, duplicate keys read consistently, deep nesting refused, speed clamped to 0.1..50, odd seeds handled. Fail: no size limit (F-44) |
| Edge values | 14 | 3 | 11 | Weights −1000 / 0 / 1e308 (F-40, F-41); car_id `P9`, `""`, `p1`, 2 MB; floors 0 / 41 / −3 (F-44); replay paths (F-45; `/etc/hosts` and `README.md` refused without leaking) |
| **Total** | **262** | **245 (93.5%)** | **17** | 16 failures are F-40..F-45; 1 minor, not filed |

### Coverage and requirements
Measured with coverage.py 7.18 (branch mode) over the nine C1 probes:
`python qa/probes/api/c1_stats.py` → `qa/evidence/C1-stats-coverage.txt`.

| Measure | Result |
|---|---|
| POST endpoints | 21 / 21 (100%), each with ≥1 wrong-role and ≥1 malformed request |
| Functions in `api/` | 39 / 42 (93%); not reached: `GET /scenarios`, the live `/ws` push loop (needs a running server) |
| Statements in `api/` | 287 / 304 (94%) |
| Condition branches in `api/` | 52 / 62 (84%) |
| SRS IDs checked | 13 / 89 (15%), the ones where access or input is involved |

- **Met (2):** CC-01, SYS-03.
- **Partly met (1):** SIM-03: replay works, but it opens any file (F-45).
- **Not met (10):** FRT-01, CC-04, EMG-04 (F-42); DOOR-03 (F-43); SEN-03, SEN-06, CB-02 (F-40);
  UI-01, UI-05 (F-41); SEN-01 (F-44). "Not met" means we found an input that breaks it, not
  that it fails in normal use.

Platform check: on macOS 27.0.1 (Apple M3, 16 GB) Team 3's suite gives 671 passed, 1 skipped
and AT-01's log sha256 is `c9785864…f979`, the same as on Linux and Windows
(`qa/evidence/C1-baseline-pytest-macos.txt`, `qa/evidence/C1-baseline-at01-macos.txt`).

## Findings
| ID | Title | Severity | Requirement | Location | Derivation | Team 3 verdict |
|---|---|---|---|---|---|---|
| [F-40](../../findings/F-40-negative-weight-hides-overload.md) | Negative passenger weight hides an overload; car departs with 1120 kg | Critical | SRS 7.5, SEN-03, CB-02, SEN-06 | `cabin/cabin.py:654`, `:227` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-41](../../findings/F-41-infinite-load-breaks-snapshot.md) | Finite weights sum to inf; /snapshot 500, UI stops | Medium | `api/commands.py` claim; UI-01/05 | `cabin/cabin.py:227`; `api/app.py:96`, `:120` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-42](../../findings/F-42-self-declared-role.md) | Role is a body string; anyone acts as any role | Medium | 2.3, FRT-01, 7.1, CC-04 | `api/commands.py:76`, `:95` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-43](../../findings/F-43-door-any-car.md) | /door accepted for any car from any client | Medium | PROJECT_PLAN REST table; DOOR-03 | `contracts/ui.py:249`; `contracts/messages.py:185` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-44](../../findings/F-44-unknown-car-accepted.md) | Unknown car_id accepted; anonymous alarm for "P9" | Medium | 7.7, SEN-01 | `api/commands.py:118`; `app/runner.py:110` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-45](../../findings/F-45-replay-any-path.md) | /sim/replay opens any path; a named pipe hangs it | Medium | D-59, SIM-03 | `app/runner.py:138`; `app/replay.py:13`; `api/app.py:197` | Claude Code (Claude Opus 5.5) | Not sent |

Full write-ups in `qa/findings/`; evidence in `qa/evidence/`.

## What we could not test, and why
- Against a running uvicorn server: all probes are in-process, so F-45's claim that the whole
  event loop blocks is inferred from the code (`async def` + synchronous open), not measured.
- `/sim/replay` with `/dev/zero`: not run, an unbounded read would exhaust the tester's memory.
- `/mission/confirm` with a negative cargo weight: same gap as F-40 by code reading
  (`cabin/cabin.py:805`), not reproduced.
- Real authentication cannot be tested: none exists (F-42).

## Verdict on this area
The role gate is done carefully: every endpoint refuses a missing, unknown or wrong role before
anything reaches the simulation, Control Center checks the role a second time, and the parser
refuses NaN, Infinity, deep nesting and wrong JSON types. It stops at *values*: numbers are
checked for type but not range, identifiers are not checked at all, and the role itself is
trusted. The most serious consequence is F-40, an invalid weight that lets a car move overloaded.

## Slide notes
- F-40: the three-row table (no ghost / −1000 kg / 0 kg), P2 at floor 14 in AUTO with 1120 kg
  aboard. Live: `python qa/probes/api/f40_negative_weight.py`.
- F-42: one anonymous client gets a MEDICAL mission and recovers a faulted car. Show the 0/82
  role-matrix result next to it: the gate works, but it trusts the body.
