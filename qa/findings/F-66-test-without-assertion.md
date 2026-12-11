# F-66 — The test for automatic fallback to fakes (D-60) never reaches its assertion

| Field | Value |
|---|---|
| Requirement | DECISIONS D-60 ("`auto` (the default): use the real package if it can be imported, otherwise the fake, and print which one was chosen") |
| Location | `tests/engine/test_app.py:44`–`:49`; unchecked code: `app/modules.py:29` |
| Severity | **Low** — a development convenience; no SRS requirement depends on it. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Mutation, coverage run of the tests and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

## Summary
The test loops over the three modules and skips every one whose real package exists. Since Phase 2 all three exist, so the loop body never gets past `continue` and the test passes without checking anything. It made sense while the modules were still being written.

## Steps
```bash
python qa/probes/mutation/run_mutations.py T13   # about 2 minutes
```

## Input
Mutation T13: the fallback line in `app/modules.py` replaced by `raise RuntimeError`. Full suite.

## Expected
D-60: a missing real package gives the fake and a label saying so. The test named after it fails when the fallback is broken.

## Actual
T13 survives: 671 passed, 1 skipped.

Coverage of the test files shows the same: lines 48–49, the call and the assertion, never ran. Over all 410 test functions this is the only one we found that asserts nothing. (Lines 54–55 of the same file are the one openly skipped test.)

## Evidence
- `qa/evidence/D1-mutation-T13.txt`
- `qa/evidence/D3-test-lines-not-run.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
