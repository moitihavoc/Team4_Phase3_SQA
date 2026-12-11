# F-60 — AGE_LIMIT has no effect: 60 s, 0 s and 10⁹ s give identical runs, and the DC-06 test cannot tell

| Field | Value |
|---|---|
| Requirement | DC-06 ("Protect a Hall Call aged ≥ AGE_LIMIT = 60 s by evaluating its earliest feasible assignment ahead of ordinary new work"); NFR-03 ("An AGE_LIMIT of 60 s triggers protection"); PROJECT_PLAN TH-04 ("AGE_LIMIT protection") |
| Location | `dispatch/controller.py:431` (`_plan`, sort key); `contracts/config.py:55`; test: `tests/contract/test_dispatch.py:358` |
| Severity | **Low** — rubric: an inconsistency with no functional effect. Calls are always planned oldest first, so an aged call does go ahead of newer ones and DC-06's outcome is met. What is missing is the 60 s trigger that NFR-03 names. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Probe, mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

## Summary
The pending calls are sorted by `(age < AGE_LIMIT_S, created_at, request_id)`. Older calls come first under `created_at` anyway, so the first element never changes the order. The constant is dead: tuning it does nothing, and the test named after DC-06 passes with any value, or with the rule deleted.

## Steps
```bash
python qa/probes/mutation/probe_age_limit.py
# same point through Team 3's suite (about 4 minutes):
python qa/probes/mutation/run_mutations.py C19 C20 G19
```

## Input
Five random-traffic scenarios (seeds 1, 2, 3, 101, 102), each run with `AGE_LIMIT_S` = 60, 0 and 10⁹. In total 240 calls wait 60 s or more.

## Expected
> DC-06 / NFR-03: the 60 s limit triggers protection.

With 240 calls past the limit, switching the limit off (10⁹) or always on (0) changes at least one run, and the DC-06 test fails when the rule is removed.

## Actual
The log of every run is byte-identical for all three limits (same sha256 per seed).

| Mutation | Change | Suite |
|---|---|---|
| C19 | `AGE_LIMIT_S` 60 → 600 | 671 passed |
| C20 | `AGE_LIMIT_S` 60 → 0 | 671 passed |
| G19 | the age term deleted from the sort key | 671 passed |
| G20 (check) | the age term inverted: young calls first | 1 failed, so order itself *is* tested |

`test_DC_06_call_older_than_age_limit_goes_first` uses a 62 s and a 52 s old call. The 62 s one is also simply the older one, so plain first-come-first-served passes. The test also passes on Team 3's fake dispatch, whose docstring says it does not implement AGE_LIMIT (`fakes/dispatch.py:16`).

## Evidence
- `qa/evidence/F-60-age-limit.txt`
- `qa/evidence/D1-mutation-C19.txt`, `-C20.txt`, `-G19.txt`, `-G20.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
