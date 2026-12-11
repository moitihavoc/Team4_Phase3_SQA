# F-64 — Five agreed constants can change without a test failing

| Field | Value |
|---|---|
| Requirement | DECISIONS D-07 (75 kg per passenger), D-10 (ACK timeout 2 s; REQ-04), D-31 (300 s drain), D-35 (30 SATSA evaluations; OPT-03), D-76 (30-day month) |
| Location | `contracts/config.py:46`, `:56`, `:80`, `:81`, `:90` |
| Severity | **Low** — all five values are correct today and the SRS leaves them open; only Team 3's own decisions fix them. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

## Summary
We changed 43 constants or sets in `contracts/config.py`, one at a time. 36 changes were caught. Of the 7 that were not, two belong to AGE_LIMIT (F-60); these are the other five. The tests read the value from `config.py` instead of stating the agreed number, so test and code move together.

## Steps
```bash
python qa/probes/mutation/run_mutations.py C14 C21 C36 C37 C39   # about 5 minutes
```

## Input
Each constant changed alone in a throwaway worktree of `b05f50b`, full suite.

## Expected
DECISIONS.md: "Constants listed here live in `contracts/config.py`". Changing an agreed value makes at least one test fail.

## Actual
| Mutation | Constant | Change | Suite |
|---|---|---|---|
| C14 | `DEFAULT_PASSENGER_KG` | 75 → 80 | 671 passed |
| C21 | `ACK_TIMEOUT_S` | 2 → 3 | 671 passed |
| C36 | `DRAIN_S` | 300 → 30 | 671 passed |
| C37 | `SATSA_MAX_EVALS` | 30 → 55 (the whole grid) | 671 passed |
| C39 | `WEAR_MONTH_S` | 30 days → 1 day | 671 passed |

`ACK_TIMEOUT_S` deserves a test most: it decides how long a lost ACK keeps a call waiting. Even 2 → 20 s (C22) is caught by one test only, and that test checks whether the random generator reached enough different cases, not the timeout.

## Evidence
- `qa/evidence/D1-mutation-C14.txt`, `-C21.txt`, `-C22.txt`, `-C36.txt`, `-C37.txt`, `-C39.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
