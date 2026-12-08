# Team 4 – Phase 3 setup

We are reviewing Team 3's Smart Elevator System against `docs/SRS-Group2-v1.1.pdf`, pinned to
commit **`b05f50b`**. Deadline: **Fri 11 Dec** (finding freeze Wed 9 Dec).
Full plan, rubric and task split: [`phase3_plan.md`](phase3_plan.md).

Repo: `git@github.com:moitihavoc/Team4_Phase3_SQA.git`, a fork of
[nguyencungthanh/SRS-System](https://github.com/nguyencungthanh/SRS-System). Every file **outside
`qa/`** is Team 3's code at `b05f50b` and stays untouched; everything we write goes under `qa/`.
No adaptive-learning work for this deadline.

## 1. Get the code
```bash
git clone git@github.com:moitihavoc/Team4_Phase3_SQA.git
cd Team4_Phase3_SQA
git remote add upstream https://github.com/nguyencungthanh/SRS-System   # Team 3, read-only
git diff --stat b05f50b HEAD -- . ':(exclude)qa'                         # must print nothing
```
Do **not** merge `upstream/main`: our evidence is pinned to `b05f50b`, even if Team 3 pushes fixes.

## 2. Environment (Python 3.12+) — verify the baseline
```bash
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q                                   # expect: 671 passed, 1 skipped (~90 s)
ruff check .                                # expect: All checks passed!
python -m app.headless --scenario AT-01     # expect: 8.0 / 58.0 / 64.0 s
python -m app                               # web UI on http://localhost:8000
```
If any of these differs on your machine, tell the group before doing anything else — it is either a
setup problem on our side or a finding. Write your Python version and OS into every finding.

Extra tools only where a workstream needs them, never added to `requirements.txt`:
`pip install pytest-cov` (Cuong, D-2); a second interpreter, Python 3.13, for the replay check (Giap, E-2).

## 3. Who does what, and where

| Person | Workstream | Branch | Writes in |
|---|---|---|---|
| Felix | WS-A Requirements conformance + coordination | `qa/felix-conformance` | `qa/matrix/`, `qa/notes/` |
| Nhan | WS-B Behavioural and scenario testing | `qa/nhan-scenarios` | `qa/probes/scenarios/` |
| Phuc | WS-C API, UI and robustness | `qa/phuc-api` | `qa/probes/api/` |
| Cuong | WS-D Test-suite and SQA audit | `qa/cuong-sqa-audit` | `qa/probes/mutation/`, `qa/results/mutation.md`, `qa/results/coverage.md` |
| Giap | WS-E Reproducibility and claims audit | `qa/giap-repro` | `qa/probes/repro/`, `qa/results/reproduction.md` |
| Hien | WS-F Report, presentation, evidence; register owner, PR reviewer | `docs/...` | `qa/findings/register.md`, `qa/report/` |

Everyone also writes their own `qa/findings/F-xx-*.md` (IDs from your block: Felix F-01–19,
Nhan F-20–39, Phuc F-40–59, Cuong F-60–79, Giap F-80–99) and `qa/evidence/` files.

```bash
git checkout main && git pull
git checkout -b <your-branch>
# work, commit small, only under qa/
git push -u origin <your-branch>     # open a PR into main; Hien reviews; merge at least daily
```

## 4. Rules
- **Do not modify Team 3's code.** No commit touches anything outside `qa/`; the check in §1 must stay empty.
- **Expected result first**, written from the SRS (with its ID) before you run anything.
- **One reproduction command per finding**, run from the repo root, re-run by your checker before filing.
- **Every finding cites an SRS ID or an explicit claim** (README row, `DECISIONS.md` D-xx, docstring), or it is Low.
- Probes in `qa/probes/` must each run on their own from the repo root and pass `ruff check qa/`.
- Write run output into `qa/evidence/` (or outside the repo), never into Team 3's folders.

## 5. Filing a finding
1. Copy [`findings/TEMPLATE.md`](findings/TEMPLATE.md) to `qa/findings/F-xx-<slug>.md`; fill
   *Requirement* and *Expected* first.
2. Reproduce, e.g.
   `python -m app.headless --scenario AT-03 --trace qa/evidence/F-xx-trace.jsonl --log qa/evidence/F-xx-log.jsonl`,
   and save the output under `qa/evidence/F-xx-*`.
3. Pick a severity from the rubric in `phase3_plan.md` (not by feel).
4. Your checker (Felix → Nhan → Phuc → Cuong → Giap → Felix) re-runs the command and signs *Checked by*.
5. Add the row to [`findings/register.md`](findings/register.md) in your PR. Hien files it and, after the
   freeze, sends the list to Team 3 and records their response.

## 6. Commands that would change Team 3's files — use these forms

**Mutation probing (Cuong, D-1)** — never in this checkout. Use a throwaway worktree:
```bash
git worktree add --detach ../g3-mutation b05f50b
cd ../g3-mutation
# edit ONE constant in contracts/config.py, then:
git diff > ../Team4_Phase3_SQA/qa/evidence/D1-mutation-01.diff && pytest -q | tail -3; git checkout .
cd ../Team4_Phase3_SQA && git worktree remove ../g3-mutation    # when finished
```

**Re-running the studies (Giap, E-1)** — both default to writing into `results/`; redirect with `--out`:
```bash
python -m optimization --method compare --quick --out qa/evidence/E1-optimization   # ~20 s
python -m optimization.wear --out qa/evidence/E1-wear
diff results/wear.md qa/evidence/E1-wear/wear.md
```

**Replay check (Giap, E-2)**:
```bash
python -m app.headless --scenario AT-03 --trace qa/evidence/E2-trace.jsonl
python -m app.headless --replay qa/evidence/E2-trace.jsonl     # expect: replay: IDENTICAL
```

If `git status` ever shows a modified file outside `qa/`, restore it with `git checkout -- <path>`
before you commit.
