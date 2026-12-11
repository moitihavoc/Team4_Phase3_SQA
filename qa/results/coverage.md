# D-2 Coverage — `dispatch/`, `cabin/`, `control_center/` @ `b05f50b`

Owner: Cuong. Raw output in `qa/evidence/D2-coverage.txt` (branch coverage, 671 passed / 1 skipped,
throwaway worktree). *Cover* counts branches as well as statements. Line numbers are at `b05f50b`.

| Module | Statements | Missed | Cover | Uncovered lines that implement a requirement | Requirement | Finding |
|---|---|---|---|---|---|---|
| `cabin/cabin.py` | 488 | 2 | 99% | `:778` and `:780`: refuse the mission handoff when load evidence conflicts / a sensor is invalid | SEN-05, SEN-06 | [F-65](../findings/F-65-rules-without-a-test.md). Probed by us: the code is **right** (`qa/evidence/D2-handoff-guard.txt`), only the test is missing |
| `cabin/` other 5 files | 181 | 0 | 100% | none | — | — |
| `control_center/` (4 files) | 236 | 0 | 100% | none | — | — |
| `dispatch/planning.py` | 124 | 11 | 88% | `:118`–`:124`: departure time when the door cycle was not observed; `:175`: no grouping with a hall stop of unknown age | DC-01, DC-03 | — fallback for a state `controller.py` always tracks |
| | | | | `:38`, `:40`, `:63`, `:198`, `:203`, `:205`, `:208`, `:219`: repeated eligibility and input checks | DC-02 | — the caller already filtered these cases, or an earlier check catches them |
| `dispatch/controller.py` | 295 | 4 | 97% | `:171` telemetry from an unknown car; `:208` release reported by a car that does not own the mission; `:390` timer before expiry; `:111` unknown message | SEN-01, REQ-04 | — defensive returns |
| `dispatch/missions.py` | 48 | 1 | 97% | `:62`: exclude a car above MAX_LOAD from a mission | MED-01 | — normally reported as mode `OVERLOAD_HOLD` first, which is tested |
| `dispatch/state.py`, `__init__.py` | 39 | 0 | 100% | none | — | — |

Outside the three modules: `api/` 96%, `simulation/` 95–98%, `contracts/codec.py` 86% (type-error
branches only). Total for everything measured: 3007 statements, 44 missed, **97%**.

**Not measured:** `web/`. No test runs the JavaScript; two tests only search its source text, see
[F-63](../findings/F-63-ui-requirements-untested.md).

## What the number means
97% is high and honest: it comes from tests that make assertions, not from scripts that only run.
But coverage shows which lines *ran*, not which were *checked*. `dispatch/controller.py:431`
(the AGE_LIMIT rule, DC-06) is covered, and the limit can be set to 0 or 600 s without one test
failing ([F-60](../findings/F-60-age-limit-has-no-effect.md)). The mutation table answers that
question: [`mutation.md`](mutation.md).
