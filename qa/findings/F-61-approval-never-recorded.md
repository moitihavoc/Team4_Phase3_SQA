# F-61 — The stored optimization record never contains the approval decision, and the NFR-06 test accepts that

| Field | Value |
|---|---|
| Requirement | NFR-06 ("Offline SATSA runs shall record candidate configurations, … held-out evaluation metrics and Control Center approval decisions"); LOG-04 ("… candidate θ and approval status") |
| Location | `optimization/report.py:369` (`_write_jsonl`); `app/runner.py:173` (`_optimize`, writes no file); tests: `tests/engine/test_requirements.py:217`, `:268` |
| Severity | **Medium** — rubric: requirement partially met. Candidates, seeds, fitness and held-out metrics are stored for the offline study; the approval decision is not. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Probe, mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

_Possible overlap: Giap (WS-E) covers the optimization study, Felix the NFR-06 row of the matrix. Settle at the sync._

## Summary
The only code that writes an approval record writes the constant `PENDING`. A run that *can* be approved (started from the UI) writes no file at all: its candidates and the supervisor's decision exist only in memory. So nobody can later see from the stored record which configuration was approved. The test named after NFR-06 asserts `PENDING`, so it locks the gap in.

## Steps
```bash
python qa/probes/mutation/probe_optimization_record.py      # under a minute
python qa/probes/mutation/run_mutations.py T01 T02          # about 4 minutes
```

## Input
Scenario AT-01, real modules. `OPTIMIZE method=SATSA quick=True` (what the UI button sends), then `PolicyDecision(run_id, approve=True, role=SUPERVISOR)`.

## Expected
> NFR-06: offline SATSA runs record … Control Center approval decisions.

After the approval, a stored record of the run says it was approved.

## Actual
- In memory: `RUN-0001 … decision=APPROVED`. Files written by the run: **none**.
- `results/optimization_runs.jsonl`: `{"type": "approval", "status": "PENDING", "note": "decided in Control Center (OPT-06)"}`.

Team 3 may argue that Control Center's audit log holds the decision. It does (`control_center/center.py:351`), but in memory and separate from the run record; a reset clears it (`app/runner.py`, `_new_engine`: "A reset or replay loses Control Center's memory"), and the web server has no option to write its event log to a file (`app/__main__.py`; only `app.headless` has `--log`).

**Why the suite does not notice.** `test_NFR_06_offline_runs_record_everything_the_srs_lists` reads the *committed* file in `results/`, not the output of the current code. Two mutations of the writer survive all 671 tests:

| Mutation | Change in `optimization/report.py` | Suite |
|---|---|---|
| T01 | inputs (seeds, λ, μ) and summary written as `{}` | 671 passed |
| T02 | every candidate written with `objective: null`, `rejected: []` | 671 passed |

## Evidence
- `qa/evidence/F-61-optimization-record.txt`
- `qa/evidence/D1-mutation-T01.txt`, `-T02.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
