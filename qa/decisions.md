# Team 4 decisions log – Phase 3

Decisions about how *we* run the review (not Team 3's `DECISIONS.md`, which is under review).
Newest last. To change one, add a new entry that supersedes it rather than editing the old one.

| ID | Date | Decision | Why | Status |
|---|---|---|---|---|
| Q-01 | 7 Dec | Our repo is a fork of Team 3's `SRS-System`; all our work lives in `qa/`. Every file outside `qa/` stays exactly as at `b05f50b`. | Felix's plan asked for a separate repo with their code read-only; the fork gives the same guarantee with less setup. Checked by `git diff --stat b05f50b HEAD -- . ':(exclude)qa'` being empty. | Agreed |
| Q-02 | 7 Dec | Evidence is pinned to commit `b05f50b`. We never merge `upstream/main`. | Findings must stay reproducible even if Team 3 pushes fixes. | Agreed |
| Q-03 | 8 Dec | The adaptive-learning extension is **not** part of the Fri 11 Dec deadline. `adaptive/`, `evaluation/`, `tests_g4/`, `presentation/` removed. | Corrected requirement for this deadline. Revisit only if a later phase asks for it (old draft: commit `9b4a458`). | Agreed |
| Q-04 | 8 Dec | Adopt Felix's *Phase 3 — Task Assignment* (rules, severity rubric, finding template, workstreams, schedule) as the plan — `phase3_plan.md`. | More sound than the earlier draft once the adaptive work is out. | Agreed |
| Q-05 | 8 Dec | **Everyone tests.** No report-only role: each owner files and evidences their own findings, writes their own report section, and presents it. Supersedes WS-F in Felix's plan. | The person presenting a finding should be the one who found and can reproduce it; also spreads the testing load. | Agreed |
| Q-06 | 8 Dec | Hien owns WS-B (behavioural and scenario testing). | Follows from Q-05. | Agreed |
| Q-07 | 8 Dec | WS-C is split: Phuc WS-C1 (access control, input validation), Nhan WS-C2 (lifecycle, live stream, UI). | Nhan's WS-B went to Hien; WS-C was the largest stream and Phuc also makes the deck. | Agreed |
| Q-08 | 8 Dec | Phuc generates the slide deck from the finished report by default; no separate delegation. | Quick job; Phuc usually does it. | Agreed |
| Q-09 | 8 Dec | Finding IDs in blocks: Felix F-01–19, Hien F-20–39, Phuc F-40–49, Nhan F-50–59, Cuong F-60–79, Giap F-80–99. | Six people filing in parallel without ID collisions. | Agreed |
| Q-10 | 8 Dec | Checker rota Felix → Hien → Phuc → Nhan → Cuong → Giap → Felix. The checker re-runs the command, reviews the PR, and sends back findings without a command or requirement ID. | Replaces the register-owner role from WS-F. | Agreed |
| Q-11 | 8 Dec | Felix (coordinator) sends the filed findings to Team 3 after the freeze and records their response. | Was Hien's under WS-F; Felix already chairs the syncs. | Agreed |
| Q-12 | 8 Dec | Schedule compressed to Mon 7 – Fri 11 Dec; finding freeze end of Wed 9 Dec; report and rehearsals Thu 10 Dec. | Felix's plan has six relative days; we have five. | **Felix to confirm** |
| Q-13 | 8 Dec | Commands that write into Team 3's folders are run in safe forms: mutation testing in a throwaway `git worktree`, studies with `--out qa/evidence/...`, traces into `qa/evidence/`. | Keeps Q-01 true while still running every probe in the plan. | Agreed |
| Q-14 | 8 Dec | Progress tracked in `qa/PROGRESS.md` (milestones + per-person checklists), ticked in each person's own PRs. | One place to see where we are before each sync. | Agreed |
| Q-15 | 9 Dec | Follow the instructor's report guide: one bug report per team plus a zip of all evidence; every finding gives explanation, code location, test case (input / expected / actual), how it was derived (manual or which Gen AI tool), and Team 3's review. Finding template and register extended accordingly. | Instructor's guide, 9 Dec. | Agreed |
| Q-16 | 9 Dec | Findings go to Team 3 on a rolling basis as soon as they are *Checked*; Team 3's verdict due Thu 10 Dec 18:00. Supersedes the "after the freeze" timing of Q-11. | Team 3's review is required (Q-15) and needs time; sending only after the freeze leaves them under a day. | Agreed |
| Q-17 | 9 Dec | Any AI help with probes, scripts or test cases is disclosed in the finding's *Derivation*, naming the tool and model. Expected results are always written by hand from the SRS. | Instructor item 4; keeps the expected-result-first rule meaningful. | Agreed |

## Open points

| # | Question | Who decides | By |
|---|---|---|---|
| O-1 | Confirm the pinned dates (Q-12), especially whether submission and presentation are both on Fri 11 Dec. | Felix | Tue 8 Dec sync |
| ~~O-2~~ | ~~Is Team 3's confirmation required?~~ **Resolved 9 Dec: yes** — the instructor's guide requires the implementation team's review of every bug (Q-15, Q-16). | — | — |
