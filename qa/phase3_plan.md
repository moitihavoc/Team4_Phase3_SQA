# Phase 3 task split – Group 4 (Hien, Felix, Giap, Nhan, Cuong, Phuc)

## Context
Phase 3 = SQA on Group 3's elevator system (`SRS-System/`, Python 3.12, pytest, 671 tests claimed, 89 SRS IDs, 40 floors, cars P1-P4 + goods car G1). We must (a) test/debug it and get bugs confirmed by Group 3, (b) extend it so it learns traffic patterns and adapts, (c) present next Friday (~5 days). Learning algorithm is undecided.

## Key facts from exploration (hook points)
- Dispatch: `dispatch/controller.py` `_plan()` / `_pick()` (adds wear penalty; ideal place for a learned score).
- Runtime-swappable `Policy(R, W)` via Control Center; offline tuner in `optimization/` (grid, SATSA, `evaluator.py`).
- Traffic: `scenarios/traffic.py` is uniform Poisson only -> need realistic patterns (up-peak, down-peak, lunch).
- Data: `--log` / `--trace` / `Engine.bus.log`; metrics in `simulation/metrics.py` (J = mean wait + 0.5*P95 + 100*unserved).
- Constraints: deterministic (no wall clock, no unseeded random), stdlib only (no NumPy without agreement), `contracts/`, `simulation/`, `scenarios/`, `app/` are "owned" by Group 3 -> put our adaptive code in a NEW package (e.g. `adaptive/`) and wire in with minimal edits.

## Recommended learning algorithm (lightweight, stdlib, deterministic)
Time-bucketed demand model: bucket the day (e.g. 15-min slots), keep an EWMA of origin/destination demand per slot (arrival rate, up/down/inter-floor mix). Use it for:
1. Predicting current pattern -> pick best `(R, W)` / dispatch mode per pattern (reuse SATSA/grid offline results as lookup table).
2. Pre-positioning idle cars toward predicted hot floors (lobby in morning, upper floors at lunch return).
Optional stretch: tabular Q-learning/bandit over (pattern x policy). EWMA first; it's explainable in a presentation.

## Workstreams (one owner each, pairs where noted)

| # | Owner | Workstream | Deliverables |
|---|-------|-----------|--------------|
| 1 | **Hien** (lead) | Coordination, test plan, integration, presentation owner | Test plan/strategy, task board, daily sync, merges, final slide deck assembly, rehearsal |
| 2 | **Felix** | Functional/acceptance testing vs SRS | Run existing 671 tests + AT-01..AT-06, map SRS IDs -> tests, find coverage gaps, write new black-box tests, bug reports for dispatch/cabin/control-center |
| 3 | **Giap** | Debugging & edge cases / robustness | Fault injection, `tests/cabin/EDGE_CASES.md` follow-up, boundary floors, door/overload/safety veto, determinism/replay check (`--replay` IDENTICAL), root-cause + suggested fixes |
| 4 | **Nhan** | Traffic data & benchmark | Realistic scenario generators (up-peak/down-peak/lunch/mixed, weekday cycle) in new `adaptive/traffic_patterns.py`; baseline metrics of current COMMITMENT dispatch (J, mean/P95 wait) for before/after comparison |
| 5 | **Cuong** | Adaptive learner (core) | `adaptive/` package: demand model (EWMA per time slot), pattern classifier, policy selector; deterministic, stdlib-only, unit tests |
| 6 | **Phuc** | Adaptive integration + evaluation | Hook learner into `Dispatch._pick()` / Policy proposal path / idle parking; run A/B vs baseline over Nhan's scenarios using `optimization/evaluator.py`; charts + results table |

Pairing: Cuong+Phuc agree the learner<->dispatch API on day 1; Nhan feeds scenarios/baseline to Cuong+Phuc; Felix+Giap share a bug tracker and cross-review each other's reports; Hien reviews everything and handles Group 3 liaison.

## Collaboration setup (currently: only a local clone of Group 3's repo)
1. **Our own repo, not Group 3's.** Hien creates a GitHub repo `group4-elevator-phase3` by forking/importing Group 3's repo (keep `upstream` remote pointing at Group 3 so we can pull their fixes). Add the 5 teammates as collaborators. Never push to Group 3's repo; send bug reports instead.
2. **Branching:** `main` = protected, merge only via PR with 1 review (Hien reviews). Branches per owner: `test/felix-functional`, `test/giap-edgecases`, `data/nhan-traffic`, `adaptive/cuong-learner`, `adaptive/phuc-integration`. Small PRs, merge at least daily; rebase on `main` before PR.
3. **Folder ownership (avoids merge conflicts):**
   - `qa/` (new): `qa/test_plan.md`, `qa/bugs/BUG-###.md`, `qa/bug_log.csv`, `qa/results/` (Felix, Giap)
   - `tests_g4/` (new): our added pytest tests, split `functional/`, `edge/`, `adaptive/` (Felix, Giap, Cuong)
   - `adaptive/` (new): learner + traffic patterns (Cuong, Nhan)
   - `evaluation/` (new): A/B scripts, charts, results tables (Phuc)
   - `presentation/` (new): slides + speaker notes (Hien)
   - Group 3's code: edit only the minimal hook lines in `dispatch/controller.py` (Phuc only) behind a flag/new `DispatchAlgorithm` value so baseline behaviour is unchanged and can be toggled for A/B.
4. **Environment:** same Python 3.12 + `.venv` from `requirements.txt`; no new deps without team agreement (matplotlib for charts allowed only in `evaluation/` as an optional dev dependency, listed in `requirements-dev.txt`). Everyone runs `ruff` + subset of `pytest` before PR.
5. **Communication:** one group chat, 15-min daily standup, shared bug sheet (Google Sheet mirroring `qa/bug_log.csv`), one shared Google Slides deck.
6. **Bug workflow:** found -> reproduce with a trace file (`--trace`) -> write `BUG-###.md` -> second tester confirms -> Hien sends to Group 3 -> status Confirmed/Disputed/Fixed recorded.
7. **Definition of done per PR:** tests pass, replay IDENTICAL, doc updated.

## Outputs of this plan (what we hand in / present)
1. **Test plan + test report** (`qa/`): scope, strategy, SRS-ID coverage matrix, execution results.
2. **Bug report set**: numbered bug reports with repro traces, severity, and Group 3's confirmation status (assignment requirement), plus summary table.
3. **New automated tests** (`tests_g4/`): added functional/edge-case tests, runnable with `pytest`.
4. **Adaptive elevator extension** (`adaptive/` + minimal hook in dispatch): learns time-of-day demand pattern, selects policy/pre-positions cars; toggleable vs baseline.
5. **Traffic scenario suite**: up-peak, down-peak, lunch, mixed-day generators with fixed seeds.
6. **Evaluation results**: before/after table + charts (mean wait, P95, unserved, J) per scenario, showing improvement and any regressions.
7. **Presentation** (`presentation/`, ~15-20 min deck + short live demo/recorded run) covering approach, bugs, adaptive design, results, lessons.
8. **Short README for Group 4 repo**: how to run tests, scenarios, and the adaptive A/B comparison.

## Timeline (to Friday)
- Day 1 (Mon): everyone sets up venv, runs `pytest` and `python -m app.headless --scenario AT-01`; Hien finalises test plan; Cuong+Phuc fix learner API; decide algorithm (go with EWMA unless team objects).
- Day 2-3: testing streams (Felix, Giap) log bugs in a shared sheet (ID, SRS ref, steps, expected/actual, severity, log/trace file). Nhan delivers scenarios + baseline by end of Day 2. Cuong delivers learner v1 Day 3.
- Day 3: send bug list to Group 3 for confirmation (required by assignment) – Hien owns this.
- Day 4 (Thu): Phuc runs A/B evaluation; freeze code; Group 3 confirmations collected; Hien builds slides.
- Day 5 (Fri morning): rehearsal; present.

## Presentation outline (Hien assembles, each owner supplies 1-2 slides)
1. Scope & approach (Hien) 2. Test strategy/coverage (Felix) 3. Bugs found, severity, confirmed by Group 3 (Giap+Felix) 4. Adaptive design & algorithm (Cuong) 5. Traffic scenarios & baseline (Nhan) 6. Results before/after, demo (Phuc) 7. Lessons/limitations (Hien).

## Risks
- Group 3's `contracts/` is frozen: keep adaptive code additive, document any required edits to contracts.
- Determinism: learner state must derive only from `now` and logged events, else replay breaks.
- Test suite takes ~4 min: run subsets during development.

## Verification
- `pytest` still green (or only known failures listed) after adaptive code is added.
- `python -m app.headless --scenario <X> --trace t.jsonl` then `--replay t.jsonl` -> IDENTICAL with adaptive enabled.
- Adaptive vs baseline J and P95 wait improve on peak-pattern scenarios and don't regress on uniform traffic.
