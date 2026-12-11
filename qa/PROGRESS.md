# Phase 3 progress tracker

Deadline **Fri 11 Dec**. Plan: [`phase3_plan.md`](phase3_plan.md) · Setup: [`SETUP.md`](SETUP.md) ·
Decisions: [`decisions.md`](decisions.md) · Findings: [`findings/register.md`](findings/register.md)

**How to use:** tick your own boxes in your own PRs (`- [x]`), and update the *Status* column of the
milestone table before each sync. A milestone is done only when every box under it is ticked.

## Milestones

| # | Milestone | Due | Exit criterion (short) | Status |
|---|---|---|---|---|
| M0 | Repo and plan ready | Mon 7 Dec | Plan, setup guide, templates on `main` | Done |
| M1 | Everyone set up, SRS read | Tue 8 Dec, midday | All six reproduce the baseline; SRS read; walkthrough held | In progress |
| M2 | Testing under way, first sync | Tue 8 Dec, end of day | Every stream has at least one probe committed; duplicates and severities agreed | Not started |
| M3 | **Finding freeze** | Wed 9 Dec, end of day | Every stream's "done when" met; every finding checked and in the register; matrix closed | Not started |
| M4 | Sections in | Thu 10 Dec, morning | Six report sections complete from the template | Not started |
| M5 | Report and deck | Thu 10 Dec, afternoon | Team 3's reviews in (18:00); report assembled with the five items per bug; evidence zip built; deck generated | Not started |
| M6 | Rehearsed | Thu 10 Dec, evening | Two rehearsals done; everyone reproduces their top finding live | Not started |
| M7 | Submitted / presented | Fri 11 Dec | One team submission: report PDF + evidence zip (+ deck); presentation given | Not started |

### M0 — Repo and plan ready (Mon 7 Dec)
- [x] Fork with Team 3's code at `b05f50b`, our work only under `qa/`
- [x] `qa/` layout: findings, matrix, notes, probes, evidence, results, report
- [x] Finding template, register, report-section template, results-table stubs
- [x] Plan, task split and setup guide merged to `main` (PRs #1, #2)
- [ ] All five teammates added as collaborators and have pushed a branch

### M1 — Everyone set up, SRS read (Tue 8 Dec, midday)
Each person: baseline reproduced (`pytest` 671 passed / 1 skipped, `ruff` clean, AT-01 = 8.0 / 58.0 / 64.0 s) and the SRS read end to end.

| | Felix | Hien | Phuc | Nhan | Cuong | Giap |
|---|---|---|---|---|---|---|
| Baseline reproduced | [x] | [ ] | [x] | [ ] | [x] | [ ] |
| SRS read | [x] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Own branch created | [x] | [x] | [x] | [x] | [x] | [ ] |
| Report section file started | [x] | [x] | [x] | [x] | [x] | [ ] |

- [ ] Felix: `qa/notes/srs-reading.md` written (done) and 30-min walkthrough held
- [ ] Open points O-1 (dates) and O-2 (Team 3 confirmation) in `decisions.md` settled

### M2 — Testing under way, first sync (Tue 8 Dec, end of day)
- [x] WS-A Felix: matrix started (all 89 IDs listed, verdicts begun)
- [x] WS-B Hien: AT-01..AT-05 + DEMO compared with README table
- [ ] WS-C1 Phuc: role probes (C-1) sent; SEC / CC rows read with Felix
- [x] WS-C2 Nhan: lifecycle probes (C-3) started
- [x] WS-D Cuong: scratch worktree set up, first mutations run
- [ ] WS-E Giap: both studies re-run with `--out qa/evidence/...`
- [ ] Sync held: duplicates killed, severities agreed, register up to date

### M3 — Finding freeze (Wed 9 Dec, end of day)
Every stream's *Done when* from the plan:
- [x] WS-A Felix: all 89 IDs have a verdict; every non-Verified row links a finding; D-01..D-79 cross-checked
- [x] WS-B Hien: ≥ 12 new scenarios in `qa/probes/scenarios/`, each with an SRS expectation written before the run
- [x] WS-C1 Phuc: every POST endpoint sent ≥ 1 malformed and ≥ 1 wrong-role request
- [ ] WS-C2 Nhan: lifecycle commands tried in every sim state; slow-client claim tested; UI issues screenshotted
- [x] WS-D Cuong: ≥ 8 mutations in `qa/results/mutation.md`; coverage summary; every surviving mutation filed
- [ ] WS-E Giap: both studies compared; replay checked on Python 3.12 and 3.13; every README "done" row has a verdict
- [ ] Every finding has a reproduction command, a requirement ID / claim, a code *Location*, a *Derivation*, and *Checked by* filled
- [ ] Every checked finding already sent to Team 3 (rolling), with the date recorded
- [ ] `findings/register.md` complete; nothing filed after this goes in the report body

### M4 — Sections in (Thu 10 Dec, morning)
| | A Felix | B Hien | C1 Phuc | C2 Nhan | D Cuong | E Giap |
|---|---|---|---|---|---|---|
| Section complete (`qa/report/sections/`) | [x] | [x] | [ ] | [ ] | [ ] | [ ] |
| Slide notes filled in | [x] | [x] | [ ] | [ ] | [x] | [ ] |

### M5 — Report and deck (Thu 10 Dec, afternoon)
- [ ] Shared parts written together: intro, environment, rubric, overall assessment, next steps
- [ ] Report assembled → `qa/report/Phase3-Review-Report.pdf`
- [ ] Phuc: deck generated from the report, each stream's evidence and severity on screen
- [ ] Team 3's verdict (and argument, if they disagree) pasted into every finding by Thu 18:00; no-answers recorded with the date sent
- [ ] Every bug in the report has the five items: explanation, location, test case (input / expected / actual), derivation, Team 3's review
- [ ] Evidence zip `Team4-Phase3-Evidence.zip` built from `qa/evidence/` + `qa/probes/`; every file named after its finding

### M6 — Rehearsed (Thu 10 Dec, evening)
- [ ] Rehearsal 1 (full run, timed)
- [ ] Rehearsal 2 with interruptions (someone attacks a severity rating)
- [ ] Each person reproduced their own top finding live from a clean terminal: Felix [ ] Hien [ ] Phuc [ ] Nhan [ ] Cuong [ ] Giap [ ]

### M7 — Submitted / presented (Fri 11 Dec)
- [ ] One team submission: report PDF + evidence zip (+ deck)
- [ ] Presentation given

## Findings count (update at each sync)

| Severity | Felix | Hien | Phuc | Nhan | Cuong | Giap | Total |
|---|---|---|---|---|---|---|---|
| Critical | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| High | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Medium | 3 | 1 | 5 | 0 | 3 | 0 | 12 |
| Low | 1 | 1 | 0 | 0 | 5 | 0 | 7 |