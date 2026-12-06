# Group 4 – Team setup

Repo: `git@github.com:moitihavoc/Team4_Phase3_SQA.git` (fork of Group 3's `nguyencungthanh/SRS-System`).
Full plan and task split: [`phase3_plan.md`](phase3_plan.md).

## 1. Get the code
```bash
git clone git@github.com:moitihavoc/Team4_Phase3_SQA.git
cd Team4_Phase3_SQA
git remote add upstream https://github.com/nguyencungthanh/SRS-System   # Group 3's repo, pull-only
```

## 2. Environment (Python 3.12+)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                                   # ~4 min; record pass/fail counts
python -m app.headless --scenario AT-01     # quick smoke run
```
No new dependencies without team agreement.

## 3. Branches (never commit directly to `main`)
| Person | Branch | Folder |
|---|---|---|
| Hien | `docs/...` | `presentation/`, `qa/test_plan.md` |
| Felix | `test/felix-functional` | `qa/`, `tests_g4/functional/` |
| Giap | `test/giap-edgecases` | `qa/`, `tests_g4/edge/` |
| Nhan | `data/nhan-traffic` | `adaptive/traffic_patterns.py` |
| Cuong | `adaptive/cuong-learner` | `adaptive/`, `tests_g4/adaptive/` |
| Phuc | `adaptive/phuc-integration` | `evaluation/`, one hook in `dispatch/controller.py` |

```bash
git checkout main && git pull
git checkout -b <your-branch>
# work, commit small
git push -u origin <your-branch>     # open a PR into main; Hien reviews
```
Pull Group 3's fixes when needed: `git fetch upstream && git merge upstream/main`.

## 4. Rules
- Deterministic code only: no wall clock, no unseeded randomness, stdlib only.
- Don't edit Group 3's `contracts/`, `simulation/`, `scenarios/`, `app/`.
- Before a PR: tests pass, `--replay` gives IDENTICAL, `ruff` clean.

## 5. Bugs
Reproduce with `python -m app.headless --scenario X --trace t.jsonl --log l.jsonl`, write `qa/bugs/BUG-###.md`
(SRS ref, steps, expected vs actual, severity, trace file), add a row to `qa/bug_log.csv`,
get a second tester to confirm, then Hien sends it to Group 3.
