# F-62 — P95, maximum wait, medical and freight times can be wrong without a test failing

| Field | Value |
|---|---|
| Requirement | LOG-03 ("record at least mean and P95 Hall Call pickup wait, … medical pickup time and freight mission completion time"); NFR-03 (P95 and maximum wait) |
| Location | Test: `tests/engine/test_requirements.py:239`. Unchecked code: `simulation/metrics.py:235`–`:236`, `optimization/metrics.py:78`, `:86` |
| Severity | **Low** — the code is right today (we recomputed the values). Only the check is missing. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Probe, mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

## Summary
The LOG-03 test uses AT-01, which has a single call, so mean, P95 and maximum are the same number (8.0). The medical and freight times are only checked to be above 0. Four mutations that make these values plainly wrong survive. P95 matters most: it is part of the objective J(θ) by which R and W are chosen.

## Steps
```bash
python qa/probes/mutation/run_mutations.py T05 T06 T07 T08   # about 4 minutes
python qa/probes/mutation/probe_metrics.py                  # the values are right today
```

## Input
Mutations T05–T08, one at a time, full suite. Probe: TRAIN-1, TRAIN-2, HOLDOUT-101, AT-03 and AT-04 with the real modules.

## Expected
> LOG-03 / NFR-03: these values are recorded and measured.

A test named after LOG-03 fails when one of them is computed wrongly.

## Actual
| Mutation | Change | Suite |
|---|---|---|
| T05 | P95 computed as the median | 671 passed |
| T06 | maximum wait returns the minimum | 671 passed |
| T07 | medical pickup time: approval time added instead of subtracted, plus 999 s | 671 passed |
| T08 | freight completion time: the same | 671 passed |

The percentile function itself is tested (`test_D_30_nearest_rank_percentiles`); its use is not. Our own recomputation from the message log matches Team 3's numbers in all five scenarios, e.g. TRAIN-1: P95 137.1 s, maximum 169.5 s; AT-03 medical 22.0 s; AT-04 freight 124.0 s.

## Evidence
- `qa/evidence/D1-mutation-T05.txt` … `-T08.txt`
- `qa/evidence/F-62-metrics-recomputed.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
