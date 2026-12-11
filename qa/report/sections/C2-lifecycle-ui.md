# WS-C2 — Lifecycle, live stream and UI (Nhan)

## Scope

This section records five C-3 lifecycle cases on Team 3's Smart Elevator System:

- Reset from RUNNING, PAUSED and STOPPED to the declared AT-01 fleet configuration (SIM-03).
- A second START while the simulation is already RUNNING (SIM-01).
- PAUSE while RUNNING, checking clock time, cabin positions and snapshot visibility (SIM-02).

## Method

The product revision was `b05f50b`. The Team 4 review branch started from `a7109d5`. All four probes sent HTTP requests through the FastAPI application using the real dispatch, cabin and control-center modules. Each probe read `/snapshot` to compare the observed state with the expectation recorded before execution.

OpenAI Codex (GPT-6) helped derive the test cases from the SRS and write the probes. Codex ran the baseline and the consecutive-reset probe. Nhan ran the other three probes.

| Probe | Test setup | Expected result recorded before execution |
|---|---|---|
| Consecutive resets | Start AT-03 with seed 3, advance to 1 s, reset to AT-01 with seed 7, then repeat the same reset immediately. | [Reset from RUNNING and PAUSED](../../probes/lifecycle/C3-reset-expected.md) |
| Reset from STOPPED | Run AT-01 with seed 0 to completion. Verify that the session is STOPPED at 80 s with P1 at floor 5, then reset to AT-01 with seed 7 in the same session. | [Reset from STOPPED](../../probes/lifecycle/C3-reset-from-stopped-expected.md) |
| Repeated START | Start AT-01 with seed 7. At 1 s, send START again and read the snapshot before and after one more runner tick. | [START while RUNNING](../../probes/lifecycle/C3-start-while-running-expected.md) |
| PAUSE | Start AT-01 with seed 7. At 1 s, send PAUSE and read the snapshot immediately and after one more runner tick. | [PAUSE while RUNNING](../../probes/lifecycle/C3-pause-while-running-expected.md) |

## Results

### Baseline

| Command | Observed result |
|---|---|
| `python -m pytest -q` | 671 passed, 1 skipped. [Test output](../../evidence/C2-baseline-pytest.txt) |
| `python -m app.headless --scenario AT-01` | P1 served the hall call at 8 s, reached the destination at 58 s and closed its doors there at 64 s. [Scenario output](../../evidence/C2-baseline-at01.txt) |
| `ruff check .` | Ruff reported 24 pre-existing lint diagnostics, all in Team 4's scenario probes. [Repository lint output](../../evidence/C2-baseline-ruff.txt) |
| `ruff check --extend-exclude qa .` | Ruff passed on the product files. A separate `git diff` confirmed that the product files matched `b05f50b`. [Product lint output](../../evidence/C2-baseline-product-ruff.txt) |

The whole-repository lint result differs from the expectation in `SETUP.md` §2, so the baseline checkbox remains open.

### Reset from RUNNING, PAUSED and STOPPED

SIM-03 requires the operator to be able to restore a declared fleet configuration. For these cases, the expected AT-01 snapshot had simulated time 0, seed 7, P1 at floor 31, and P2, P3, P4 and G1 at floor 1. The probes also recorded the resulting session state. SIM-03 does not prescribe a particular post-reset state.

| Starting state | Action | Observed result | Verdict |
|---|---|---|---|
| RUNNING | Reset AT-03 at 1 s, seed 3, to AT-01 with seed 7. | HTTP 200, `ok: true`. All five cabin positions, seed and clock matched the expectation. The session was PAUSED. | Pass |
| PAUSED | Repeat the same reset immediately after the first. | HTTP 200, `ok: true`. All five cabin positions, seed and clock matched again. The session was PAUSED. | Pass |
| STOPPED | Reset completed AT-01 at 80 s, seed 0, to AT-01 with seed 7. | HTTP 200, `ok: true`. P1 returned from floor 5 to floor 31. The other four cabins were at floor 1, the seed changed to 7 and the clock returned to 0. The session was PAUSED. | Pass |

[Run log for RUNNING and PAUSED](../../evidence/C3-reset-twice.txt) · [Run log for STOPPED](../../evidence/C3-reset-from-stopped.txt)

### Repeated START while RUNNING

SIM-01 defines the session states. For repeated START, the test expectation was that the running session would retain its clock, seed and cabin positions, then continue advancing on the next tick. The probe recorded the HTTP response separately because SIM-01 does not specify a status code for this case.

**Pass.** The second START returned HTTP 200 with `ok: true`. Immediately afterwards, the session was still RUNNING at 1.0 s with seed 7 and all five cabin positions unchanged. After one more runner tick, the clock reached 2.0 s and P1 moved from position 30.5 to 30.0. [Run log](../../evidence/C3-start-while-running.txt)

### PAUSE while RUNNING

**Pass.** The operator sent PAUSE at 1.0 s while P1 was at position 30.5. The API returned HTTP 200 with `ok: true`. The snapshot remained readable immediately after PAUSE and after one more runner tick. Both snapshots showed PAUSED at 1.0 s, with P1 at 30.5 and the other four cabins at 1.0. This matched the clock, movement and visibility expectations checked under SIM-02. [Run log](../../evidence/C3-pause-while-running.txt)

### Reproduction commands

Run each command from the repository root with the project Python environment active.

| Case | Command |
|---|---|
| Reset from RUNNING and PAUSED | `python -m qa.probes.lifecycle.reset_twice` |
| Reset from STOPPED | `python -m qa.probes.lifecycle.reset_from_stopped` |
| Repeated START while RUNNING | `python -m qa.probes.lifecycle.start_while_running` |
| PAUSE while RUNNING | `python -m qa.probes.lifecycle.pause_while_running` |

## Findings

All five cases matched their recorded expectations. No finding was filed for these cases.

## What we could not test, and why

The PAUSE probe sampled the clock, cabin positions and session state. It did not inspect door transitions or scheduled event execution during PAUSE, so those parts of SIM-02 remain unverified.

Other lifecycle cases remain pending, including commands issued while STOPPED beyond reset, replay with altered or incomplete traces, and concurrent optimization requests. The WebSocket tests (C-4) and browser UI tests (C-5) are also pending.

## Verdict on this area

Reset restored the declared AT-01 cabin positions, seed and clock from all three session states. Repeated START preserved the running session and allowed it to advance on the next tick. PAUSE kept the snapshot readable while the clock and cabin positions held steady through the next tick. These results cover the five lifecycle cases tested so far.

## Slide notes

For a reset example, show the two snapshots from the STOPPED run side by side: before reset, the clock was at 80 s and P1 was at floor 5. After reset, the clock was at 0 s and P1 was back at floor 31. This is a passing control case. A finding for the WS-C2 presentation has yet to be selected. [Evidence for the slide](../../evidence/C3-reset-from-stopped.txt)