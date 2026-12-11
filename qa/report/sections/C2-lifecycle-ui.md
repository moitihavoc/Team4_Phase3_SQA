# WS-C2 — Lifecycle, live stream and UI (Nhan)

## Scope

This section covers operator reset under SRS v1.1 SIM-03. Two probes tested reset from all three session states listed in SIM-01: RUNNING, PAUSED and STOPPED.
This section also covers a repeated START while the simulation is already RUNNING (SIM-01).

## Method

The product revision was `b05f50b`, and the Team 4 review branch was based on `a7109d5`. Both probes sent HTTP requests through the FastAPI application using the real dispatch, cabin and control-center modules. The expected results were recorded before each run.

**Probe 1 — consecutive resets from RUNNING and PAUSED.** The baseline and first probe ran on Linux x86_64 with Python 3.12.16. The probe started AT-03 with seed 3 and advanced the simulation to 1 s. It then reset to AT-01 with seed 7, read the snapshot and immediately repeated the same reset. [Expected results](../../probes/lifecycle/C3-reset-expected.md)

**Probe 2 — reset from STOPPED.** Nhan ran this probe on Windows with Python 3.12. Within one session, the probe ran AT-01 with seed 0 to completion, verified that P1 was at floor 5 and the simulation was STOPPED at 80 s, then reset to AT-01 with seed 7 and read the new snapshot. [Expected result](../../probes/lifecycle/C3-reset-from-stopped-expected.md)

OpenAI Codex (GPT-6) helped interpret the SRS, select the inputs, draft both probes and prepare this report. Codex executed the first probe. Nhan executed the second probe on Windows.

Run each probe from the repository root in the project environment:

```bash
python -m qa.probes.lifecycle.reset_twice
python -m qa.probes.lifecycle.reset_from_stopped
```

## Results

### Baseline

| Command | Observed result |
|---|---|
| `python -m pytest -q` | 671 passed, 1 skipped. [Test output](../../evidence/C2-baseline-pytest.txt) |
| `python -m app.headless --scenario AT-01` | Hall call served at 8 s, destination reached at 58 s, doors closed at 64 s. [Scenario output](../../evidence/C2-baseline-at01.txt) |
| `ruff check .` | 24 pre-existing lint diagnostics, all in Team 4's scenario probes. [Repository lint output](../../evidence/C2-baseline-ruff.txt) |
| `ruff check --extend-exclude qa .` | All product checks passed. A separate `git diff` confirmed that product files matched `b05f50b`. [Product lint output](../../evidence/C2-baseline-product-ruff.txt) |

The whole-repository lint result differs from the expectation in SETUP §2, so the baseline checkbox remains open.

### Reset tests

For each reset, the expected result was an accepted request, simulated time 0, seed 7, P1 at floor 31, and P2, P3, P4 and G1 at floor 1. SIM-03 requires restoration of the declared fleet. The probes also recorded the resulting session state as an observation.

| Starting state | Action | Observed result | Verdict |
|---|---|---|---|
| RUNNING | Reset AT-03 at 1 s, seed 3, to AT-01 with seed 7. | HTTP 200, `ok: true`. All five positions, seed and clock matched. State: PAUSED. | Pass |
| PAUSED | Repeat the same reset immediately after the first. | HTTP 200, `ok: true`. All five positions, seed and clock matched again. State: PAUSED. | Pass |
| STOPPED | Reset completed AT-01 at 80 s, seed 0, with P1 at floor 5, to AT-01 with seed 7. | HTTP 200, `ok: true`. P1 returned to floor 31, the other four cabins were at floor 1, the seed changed to 7 and the clock returned to 0. State: PAUSED. | Pass |

[Run log for RUNNING and PAUSED](../../evidence/C3-reset-twice.txt) · [Run log for STOPPED](../../evidence/C3-reset-from-stopped.txt)

### Repeated START while RUNNING

Nhan ran this probe on Windows with Python 3.12. OpenAI Codex helped draft the
probe. The expected behaviour was recorded before execution: a second START
should preserve the running session and allow the clock to continue. SIM-01
defines the session states but does not specify an HTTP status for repeated START.
[Expected result](../../probes/lifecycle/C3-start-while-running-expected.md)

| Action | Observed result | Verdict |
|---|---|---|
| Send START again while AT-01 is RUNNING at 1 s with seed 7. | HTTP 200, `ok: true`. Immediately afterwards, the state was still RUNNING at 1 s, with the same seed and all five cabin positions unchanged. One simulated second later, the clock reached 2 s and P1 moved from 30.5 to 30.0. | Pass |

Run from the repository root: `python -m qa.probes.lifecycle.start_while_running`.
[Run log](../../evidence/C3-start-while-running.txt)
## Findings

Neither probe showed a deviation from the SIM-03 reset expectation.

## What we could not test, and why

So far, we have tested reset from all three session states and repeated START while RUNNING. Other lifecycle cases, WebSocket behaviour and browser UI testing are still pending.

## Verdict on this area

Reset restored the expected AT-01 cabin positions, seed and clock from all three session states. A verdict on the full WS-C2 workstream is pending.

## Slide notes

For a reset example, show the before-and-after snapshots from the STOPPED run: P1 returned from floor 5 to floor 31 and the clock returned from 80 s to 0. A finding for presentation has yet to be selected.