# WS-D — Quality of Team 3's test suite (Cuong)

## Scope
Not "does the product work" but "would Team 3's tests tell us if it did not". Covered: the whole
`tests/` tree at `b05f50b` (410 test functions, 672 collected cases), what it covers in
`dispatch/`, `cabin/` and `control_center/`, and the suite's own claims (README "All 89 SRS
requirement IDs covered", "671 passed, 1 skipped", `pytest --fakes`). Requirements come from the
SRS; agreed values from Team 3's `DECISIONS.md`.

## Method
1. **Baseline** (D-0): 671 passed, 1 skipped; `ruff` clean; AT-01 at 8.0 / 58.0 / 64.0 s. All as
   the README says.
2. **Mutation** (D-1): change one line, run the whole suite, see whether a test fails. 90 changes
   in throwaway worktrees of `b05f50b`, plus a control run with no change (green). Runner and list:
   `qa/probes/mutation/run_mutations.py`, `mutations.py`. Each change names the requirement it
   breaks.
3. **Coverage** (D-2): statements and branches, then each uncovered line read against the SRS.
4. **Test audit** (D-3): a script lists tests without assertions, skips and requirement IDs
   (`audit_tests.py`); then we read the tests whose name promises more than their body, and turned
   each suspicion into a mutation (group T).
5. **Suite as a whole** (D-4): read the stress-test oracles; ran `--fakes` and `--fakes-all`.
6. **Probes**: for a survivor we asked "is the code wrong, or only untested?" and checked the code
   directly (`qa/probes/mutation/probe_*.py`).

**Gen AI use (Q-17):** mutations, probes and write-ups were generated with Claude Code (Claude
Opus 5.5) in sessions driven by Cuong. Each expected result cites the SRS or DECISIONS sentence it
comes from and was recorded before the run; review by Cuong pending.

## Results
**Mutation** ([full table](../../results/mutation.md))

| Group | Mutations | Caught | Survived |
|---|---|---|---|
| C: constants in `contracts/config.py` | 43 | 36 (84%) | 7 |
| G: guards and rules in the modules | 34 | 24 | 10, of which 6 cannot be noticed by any test |
| T: code behind tests that looked narrow | 13 | 2 | 11 |

Group T was picked because we expected survivors. It shows where the gaps are, not how many there
are, so the three groups must not be added up into one score.

**Coverage** ([table](../../results/coverage.md)): 97% overall. `control_center/` 100%,
`cabin/cabin.py` 99%, `dispatch/controller.py` 97%, `dispatch/planning.py` 88%. Only two uncovered
lines implement a requirement (SEN-05 / SEN-06 handoff checks); we probed them and they are right.

**Test audit** (`qa/evidence/D3-test-audit.txt`, `D3-test-lines-not-run.txt`)

| Question | Answer |
|---|---|
| The skipped test | Harmless: it tests start-up *without* `api/`, which now exists. It can never run again. |
| Tests that assert nothing | One: the D-60 fallback test skips its own loop body (F-66). |
| Is every SRS ID named by a test? | Yes, all 89. 35 of them by exactly one test. |
| Name broader than body | DC-06 (F-60), NFR-06 (F-61), LOG-03 (F-62), UI-02 (F-63) |

**`pytest --fakes`:** 621 passed, 51 skipped. Only the contract tests switch to the fakes; the
rest still runs the real modules, so a green `--fakes` run says little about the product. The
contract tests do tell real from fake: with `--fakes-all`, 41 of them fail.

**Stress tests are real oracles.** EC-11 checks 13 invariants after every message and SY-20 seven
at the end of a run. They check safety, not just "it did not crash". Evidence: removing the lock
and sensor checks together (G34) breaks 38 tests, including EC-11. Limit: SY-20 does not check the
DELAY_CAP breaches that the simulator already counts.

## Findings
| ID | Title | Severity | Requirement | Location | Derivation | Team 3 verdict |
|---|---|---|---|---|---|---|
| [F-60](../../findings/F-60-age-limit-has-no-effect.md) | AGE_LIMIT has no effect, and the DC-06 test cannot tell | Low | DC-06, NFR-03 | `dispatch/controller.py:431` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-61](../../findings/F-61-approval-never-recorded.md) | Stored optimization record never contains the approval decision | Medium | NFR-06, LOG-04 | `optimization/report.py:369` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-62](../../findings/F-62-log-metrics-values-unchecked.md) | P95, maximum, medical and freight times can be wrong unnoticed | Low | LOG-03, NFR-03 | `tests/engine/test_requirements.py:239` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-63](../../findings/F-63-ui-requirements-untested.md) | "All 89 IDs covered", but UI code never runs and the UI-02 test checks something else | Medium | README claim; UI-02 | `tests/control_center/test_api.py:389` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-64](../../findings/F-64-constants-no-test-pins.md) | Five agreed constants can change unnoticed | Low | D-07, D-10, D-31, D-35, D-76 | `contracts/config.py:46`, `:56`, `:80`, `:81`, `:90` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-65](../../findings/F-65-rules-without-a-test.md) | Five rules, two of them safety guards, can be deleted unnoticed | Low | EMG-02, DOOR-05, SEN-05, CC-04, SEN-01, DC-05 | `cabin/cabin.py:520`, `:779`, `:324`; `control_center/permissions.py:39`; `dispatch/controller.py:463` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-66](../../findings/F-66-test-without-assertion.md) | The D-60 fallback test never reaches its assertion | Low | D-60 | `tests/engine/test_app.py:44` | Claude Code (Claude Opus 5.5) | Not sent |
| [F-67](../../findings/F-67-obstruction-raises-no-alert.md) | A door obstruction raises no alert | Medium | SRS 7.5 | `cabin/cabin.py:716` | Claude Code (Claude Opus 5.5) | Not sent |

Full write-ups in `qa/findings/`; evidence in `qa/evidence/`.

## What we could not test, and why
- Mutations were chosen by hand from the SRS, not generated for every line. 84% is the score on
  *our* list, not a property of the suite.
- For three survivors (G04, G26, G30) "another guard does the same job" is our reading of the code,
  not confirmed by a run.
- The UI was not opened in a browser here; that is WS-C2. F-63 is about the tests only.
- Repeated runs to look for unstable tests: only as a side effect. The untouched suite gave
  671 / 1 each time we ran it, up to 13 copies in parallel.

## Verdict on this area
It is a good suite, clearly above what a course project needs. It checks exact times and reasons,
its contract tests can tell a real module from a fake, and its stress tests check safety rules.
What it proves well: motion, doors, load limits, route commitment, delay cap. What it only appears
to prove: the things named by a requirement ID but checked by something narrower, namely the UI,
the recorded metrics, the optimization record and the 60 s age limit. "All 89 IDs covered" means
"named by a test", not "verified".

## Slide notes
- **F-60, live in under a minute:** `python qa/probes/mutation/probe_age_limit.py`. 240 calls wait
  more than 60 s; limit 60, 0 or a billion seconds, the logs are byte-identical.
- **F-61:** the supervisor approves, the file still says `PENDING`. Show the two lines of
  `qa/evidence/F-61-optimization-record.txt` side by side.
- Put the good result next to them: 36 of 43 constants caught, and 38 tests fail when the lock and
  sensor checks are removed.
- **If asked "which constants can change without a test failing?"** `AGE_LIMIT_S`,
  `ACK_TIMEOUT_S` (2 → 3 s), `DEFAULT_PASSENGER_KG`, `DRAIN_S`, `SATSA_MAX_EVALS`, `WEAR_MONTH_S`.
- **If asked "97% coverage, so what is missing?"** Coverage says a line ran, not that a test checked
  it. The AGE_LIMIT line is covered.
