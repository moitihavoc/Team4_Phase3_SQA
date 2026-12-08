# Phase 3 plan and task split – Team 4 reviews Team 3

Adapted from Felix's *Phase 3 — Task Assignment* (issued 30 Nov / 1 Dec 2026) into this repository.
How to get set up: [`SETUP.md`](SETUP.md).

> **Scope correction (8 Dec):** the adaptive-learning extension (traffic-pattern learner, A/B
> evaluation) is **not** required for the Friday 11 Dec deadline. This plan replaces the earlier
> draft (commit `9b4a458`), whose workstreams 4–6 and the `adaptive/`, `evaluation/`, `tests_g4/`
> folders are dropped. Phase 3 is now purely independent review and debugging.

## What this phase is

We act as an independent QA team on a system none of us has seen. We **do not modify it**. We install
it, test it systematically, check it against the SRS it was built from, and document every issue
professionally. Phase 3 is 15 % of the course grade: **report 40 %, presentation 40 %, Q&A 20 %**. The
Q&A is individual: each of us answers for our own workstream.

## The system under review

[nguyencungthanh/SRS-System](https://github.com/nguyencungthanh/SRS-System) — "Smart Elevator
System" simulator: 40 floors, passenger cars P1–P4, goods car G1, a Dispatch controller, one Cabin
controller per car, a Control Center, a deterministic simulation engine, a FastAPI backend with a web
UI, and an offline tuning study. About 10,300 lines of product code and 8,700 lines of tests. Python 3.12+.

The reference document is `docs/SRS-Group2-v1.1.pdf` — the SRS written by Team 2. That document,
not our Phase-2 instincts, decides what "correct" means. **Pin every piece of evidence to commit
`b05f50b`.**

This repo is a fork of theirs: every file outside `qa/` is Team 3's code at `b05f50b`, untouched.
Everything we produce lives under `qa/`.

## What we already know (verified on a clean clone, 1 Dec)

| Check | Result | What it means for us |
|---|---|---|
| `pip install -r requirements.txt` | clean | No setup bugs to report |
| `pytest` | **671 passed, 1 skipped** in ~92 s | Their suite is green; we must test what it does not |
| `ruff check .` | all checks passed | No lint findings |
| `python -m app.headless --scenario AT-01` | 8.0 / 58.0 / 64.0 s | Hits their SRS oracle exactly |
| Requirement IDs in the SRS | **89** | Our traceability matrix has 89 rows |
| SRS IDs missing from a test name | **0** | Their coverage claim holds at ID level |

## Read this before you start

**This repository does not crash.** If we install it and click around the UI, we will find five
cosmetic bugs and write a thin report. Marks come from somewhere else:

- **A test named after a requirement is not a test that verifies it.** All 89 IDs appear in test
  names. Our job is to read the requirement's words and judge whether the test could fail if the
  behaviour were wrong.
- **Their own documents name three seams.**
  - D-76 implements a 5 % wear spread where the customer asked for 2 % ("to be confirmed with Steve").
  - D-75 is an open point where their own results show 25.55 % spread and three failed months.
  - Authentication is "deferred by design" and the caller's role arrives in the request body
    (`api/commands.py`, `ROLE_KEY`), so any client can claim any role.
- **Every finding needs one reproduction command.** A finding nobody can reproduce is an opinion,
  and it will be taken apart in the Q&A.

## Rules everyone follows

- **Do not modify their code.** No commit may touch anything outside `qa/`. We report, we do not fix.
  Probe scripts live in `qa/probes/`.
- **One command per finding**, pasted into the finding file, re-run by a second person before it is
  filed (checker rota below).
- **Every finding names an SRS requirement ID or an explicit claim** (their README table, a
  `DECISIONS.md` D-xx, a docstring). Without one, it is Low by definition.
- **Write the expected result before you run the test**, taken from the SRS. A test written after
  seeing the output proves nothing.

## Severity rubric — fixed now, not argued later

| Level | Meaning |
|---|---|
| **Critical** | Safety rule breached (movement with doors open, door interlock, two owners of one mission), data loss, or the system cannot be run as documented |
| **High** | A requirement the SRS marks essential is not met, or a core flow behaves wrongly (wrong car dispatched, mission lost, call never served) |
| **Medium** | Requirement partially met, wrong behaviour at an edge, or a claim in the README / DECISIONS not supported by the code; recovery needs a restart |
| **Low** | Usability, wording, documentation, cosmetic UI, inconsistency with no functional effect |

Finding template: [`findings/TEMPLATE.md`](findings/TEMPLATE.md). Register:
[`findings/register.md`](findings/register.md).

## Where things go

| Path | What | Owner |
|---|---|---|
| `qa/findings/F-xx-<slug>.md` | one file per finding | whoever found it |
| `qa/findings/register.md` | ID, title, severity, requirement, owner, checker, status | Hien |
| `qa/matrix/traceability.md` | 89 rows, one per SRS ID | Felix |
| `qa/notes/srs-reading.md` | what the SRS says, in our words, per section | Felix (all read) |
| `qa/probes/scenarios/` | scenario probes, each runnable alone | Nhan |
| `qa/probes/api/` | curl / httpx probes | Phuc |
| `qa/probes/mutation/` | mutation scripts / diffs to apply | Cuong |
| `qa/probes/repro/` | reproduction scripts for the studies and replay | Giap |
| `qa/results/` | mutation table, coverage summary, reproduction table | Cuong, Giap |
| `qa/evidence/` | traces, logs, screenshots, command output, named `F-xx-*` or `<task>-*` | everyone |
| `qa/report/` | `Phase3-Review-Report.pdf` and the slide deck | Hien |

**Finding IDs are allocated in blocks** so nobody collides: Felix F-01–F-19, Nhan F-20–F-39,
Phuc F-40–F-59, Cuong F-60–F-79, Giap F-80–F-99. Gaps are fine. If two streams find the same issue,
the day-2 sync keeps one and marks the other `Duplicate of F-xx` in the register.

**Checker rota** (who re-runs your command before it is filed): Felix → Nhan → Phuc → Cuong → Giap →
Felix (each person checks the next one's findings; Hien spot-checks all).

---

## Workstreams

### WS-A — Felix: Requirements conformance (and overall coordination)

**In one sentence:** build the traceability matrix that says, for each of the 89 SRS requirements,
whether this implementation actually satisfies it — judged from the SRS, not from their test names.
This matrix is the spine of the report.

- **A-1 Read the SRS cover to cover, first.** `docs/SRS-Group2-v1.1.pdf`, in one sitting, before
  opening any code. Write `qa/notes/srs-reading.md` as you go. Then run the 30-minute walkthrough
  for the whole team.
- **A-2 Build the matrix — 89 rows.** Columns: SRS ID | requirement sentence | where implemented |
  which test names it | verdict (Verified / Partially verified / Not verified / Not implemented).
  Start from the SRS and work towards the code, never the other way round.
  `grep -rn "REQUIREMENT_ID" . --include=*.py`
- **A-3 Attack the 25 highest-risk requirements.** SAF, DOOR, MOVE, EMG, SEC and the NFR table
  first. For each: read the requirement, read the test that names it, ask *could this test fail if
  the behaviour were wrong?* Where the answer is no, that is a finding: named, not verified.
- **A-4 Cross-check `DECISIONS.md` (D-01…D-79).** Flag every decision that changes observable
  behaviour against the SRS. D-76 is the clearest; find the rest.
- **A-0 Coordination.** Chair the day-2 sync; kill duplicate findings early; confirm the dates below.

| | |
|---|---|
| Deliverable | `qa/matrix/traceability.md` (89 rows) + the conformance section of the report |
| Done when | Every one of the 89 IDs has a verdict, and every Partially / Not verified / Not implemented row points at a filed finding |
| Be ready to answer | Which requirements are not verified by their suite, and how do you know? Where does the implementation leave the SRS, documented or silent? How did you judge "named" vs "verified"? |

### WS-B — Nhan: Behavioural and scenario testing

**In one sentence:** run the system the way a user would, then push it into the situations its
authors did not write scenarios for — and judge each one against the SRS.

- **B-1 Reproduce their acceptance tests.** Run AT-01 to AT-05 and DEMO; compare with their README
  table. Any number that differs on our machines is a finding (Medium: a claim not supported).
- **B-2 Write the scenarios they did not**, as files in `qa/probes/scenarios/`:
  - Boundaries: floor 0, 1, 40, 41, a negative floor.
  - Degenerate calls: hall call for the floor the car stands on; the same call pressed twice; a call
    in a direction the car cannot serve.
  - Fleet under stress: all four passenger cars faulted at once; a fault during a committed pickup;
    G1 given a passenger mission.
  - Doors and load: overload arriving exactly at door-close; obstruction repeated beyond the retry limit.
  - Lifecycle: reset mid-run; two conflicting missions submitted in the same instant.
- **B-3 Expected result first, always.** Write what the SRS says (with the ID) before running. If the
  SRS is silent, that is a finding against Team 2's document, not Team 3's code — say so.

| | |
|---|---|
| Deliverable | `qa/probes/scenarios/`, one file per case, plus one filed finding per deviation |
| Done when | At least 12 new scenarios run, each with an SRS-derived expectation recorded before the run |
| Be ready to answer | Which scenario did you expect to break the system, and what happened? How did you decide the correct behaviour? Which is most serious, and why that severity? |

### WS-C — Phuc: API, UI and robustness

**In one sentence:** attack the layer between the browser and the simulation: roles, malformed
input, lifecycle abuse, the live stream, and the UI itself.

- **C-1 Roles and access control — start here.** The role is read from the request body
  (`api/commands.py`, `ROLE_KEY`); no authentication. Send commands with somebody else's role, no
  role, an unknown role, a role the endpoint does not allow. Then check what the SRS actually requires
  (ask Felix for the SEC / CC rows) — severity depends entirely on that; do not inflate it.
- **C-2 Malformed input on every POST.** Wrong types, out-of-range floors, missing / unknown extra
  fields, empty, very large, deeply nested bodies. They already refuse NaN/Infinity and check plain
  types — look for what that misses: enums, nested objects, string lengths, duplicate keys.
- **C-3 Lifecycle abuse.** `/sim/reset` twice; start while running; commands while STOPPED;
  `/sim/replay` with a truncated, edited or foreign trace; two `/optimization/run` at once (D-68
  claims the second is refused — check it).
- **C-4 The live stream.** A WebSocket client that stops reading; one that disconnects mid-push; two
  clients at different speeds. Test their claim that a slow client only falls behind itself.
- **C-5 The UI.** Narrow window, rapid clicking, stale snapshot after reset, buttons enabled in states
  that should disallow them. Low severity, but the professor will look — screenshots, cleanly.

| | |
|---|---|
| Deliverable | Findings for the API layer + `qa/probes/api/` with the curl / httpx calls that reproduce them |
| Done when | Every POST endpoint has been sent at least one malformed request and one wrong-role request |
| Be ready to answer | What exactly can an unauthorised caller do, and what does the SRS say? Which input does their validation miss? Did any request leave the simulation unrecoverable? |

### WS-D — Cuong: Test-suite and SQA audit

**In one sentence:** judge the quality of their testing, not just the product.

- **D-1 Mutation probing.** Change **one constant at a time** in `contracts/config.py`
  (`DELAY_CAP_S`, `MAX_FLOOR`, `DWELL_S`, the wear penalty cap …) and re-run the whole suite **in a
  scratch worktree** (see SETUP §6). Any constant you can change with the suite still green is a hole
  — a hard, quotable finding against a specific requirement. Record diff + result per mutation.
- **D-2 Coverage.** Install `pytest-cov` (not pinned by them) and report uncovered branches in
  `dispatch/`, `cabin/`, `control_center/`. Uncovered code implementing a Vital requirement is a High
  finding, not a statistic.
- **D-3 Audit individual tests.** The 1 skipped test and what it would cover; tests that assert
  nothing meaningful; tests whose name claims a requirement but whose body checks something narrower.
- **D-4 Judge the test set as a whole.** System and stress tests: oracles or smoke tests? What does a
  suite that the `fakes/` can pass (`pytest --fakes`) say about its strength? Write a short, fair
  verdict: it is a good suite — say so, and say exactly where it stops.

| | |
|---|---|
| Deliverable | `qa/results/mutation.md`, `qa/results/coverage.md`, and the test-quality section of the report |
| Done when | At least 8 mutations run and recorded, and every surviving mutation filed as a finding |
| Be ready to answer | Which constants can change without a test failing? What does their suite prove vs only appear to prove? Is it a good suite? |

### WS-E — Giap: Reproducibility and claims audit

**In one sentence:** take every number they published and try to get it again.

- **E-1 Reproduce the published studies.** Re-run the tuning comparison and the wear study; compare
  line by line with `results/optimization.md` and `results/wear.md`. A number that does not come back
  is Medium — once you have ruled out your own setup (note machine and Python version).
- **E-2 Determinism and replay.** A recorded trace must replay `IDENTICAL` with a matching log sha256.
  Check on Python 3.12 **and** 3.13; if the hash differs, their reproducibility claim is version-bound.
- **E-3 The wear requirement — the richest seam.** Customer e-mail: under 2 % monthly spread; D-76
  implements 5 %. Confirm against the SRS/NFR text with Felix, then file it. D-75: a car back from
  maintenance never catches up (their table: 25.55 %, three failed months) — reproduce and file with
  their numbers and ours side by side.
- **E-4 The README status table.** Every "done" row is a testable statement. The three "deferred by
  design" items (real transport, real authentication, real fire procedures): check each against the
  SRS with Felix — deferring something the SRS requires is a finding; deferring something it does not
  is not.

| | |
|---|---|
| Deliverable | `qa/results/reproduction.md` (claim, their number, our number, verdict) + findings for every gap |
| Done when | Both studies re-run, replay checked on two Python versions, every README "done" row given a verdict |
| Be ready to answer | Which published numbers did not reproduce, and why? Is the system deterministic as claimed? What exactly does their wear-leveling requirement fail to do? |

### WS-F — Hien: Report, presentation and evidence

**In one sentence:** turn five people's findings into one professional document and a presentation
that survives the Q&A. Start on day 1, not the last evening.

- **F-1 Own the issue register.** `qa/findings/register.md`; enforce the template; send back any
  finding without a reproduction command or a requirement ID; collect evidence as findings arrive.
  After the freeze, send the filed list to Team 3 and record their response in the register.
- **F-2 Write the report.** Scope and method → environment and what we verified → severity rubric →
  requirements conformance (Felix's matrix, summarised) → findings by severity → what we could not
  test and why → overall assessment. Constructive and specific: this is a strong implementation; say
  so, then show exactly where it stops.
- **F-3 Build the presentation.** ~3 min on method, then the five strongest findings, one slide each,
  evidence on screen, severity visible; close with the overall assessment and what we would test next.
  Everybody presents their own stream — Hien owns the deck, not the talking.
- **F-4 Run two rehearsals.** The second with interruptions: someone plays the professor and attacks
  a severity rating. Everyone reproduces their own top finding live from a clean terminal.

| | |
|---|---|
| Deliverable | `qa/report/Phase3-Review-Report.pdf`, the slide deck, a complete `qa/evidence/` |
| Done when | Report finished one day before submission, two rehearsals done, every finding reproducible live |
| Be ready to answer | How did you decide the severity of the top finding? What did the team not test, and why? Overall assessment? |

---

## Order of work and sync points (pinned to Friday 11 Dec)

Felix's plan has six relative days; we have Mon 7 – Fri 11 Dec, so days 3 and 4 are merged.
Felix (A-0) to confirm or adjust.

| Date | What happens | Who |
|---|---|---|
| Mon 7 Dec (Day 1) | Everyone reads the SRS end to end and sets up (SETUP.md). Repo, template, rubric in place. 30-min SRS walkthrough. | all |
| Tue 8 Dec (Day 2) | Testing starts in parallel: B, C, D, E. Felix begins the matrix. Hien opens the register. **Sync at end of day** — compare findings, kill duplicates, agree severities. | all |
| Wed 9 Dec (Day 3–4) | Testing continues; findings filed as found, not collected on a laptop. Hien chases anything missing a reproduction command. **Finding freeze at end of day**; Felix closes the matrix. Later finds go into "what we could not test". | all |
| Thu 10 Dec (Day 5) | Report finished. Deck built. Filed list sent to Team 3. Two rehearsals, the second with interruptions. | Hien + all |
| Fri 11 Dec (Day 6) | Submit / present. Everyone able to reproduce their own top finding live, from a clean terminal. | all |

## What would make this phase fail

| Risk | How we avoid it |
|---|---|
| We click the UI and file cosmetic bugs | No requirement ID or claim behind a finding means Low, by definition. The matrix and the mutation probing carry the report. |
| Somebody fixes a bug instead of reporting it | Evaluate, do not modify. No commit touches anything outside `qa/`; mutation runs happen in a scratch worktree. |
| A finding cannot be reproduced in the Q&A | One command per finding, checked by a second person before it is filed. |
| Everything lands on the last evening | Finding freeze Wed 9 Dec. Hien collects evidence continuously from day 2. |
| The report is thin because the system is good | Then we say so, with evidence; the contribution is the conformance matrix and the mutation probing. A rigorous method that finds little beats a padded list. |
