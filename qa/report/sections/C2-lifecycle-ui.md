# WS-C2 — Lifecycle, live stream and UI (Nhan)

## Scope

First C-3 case: two consecutive operator resets to a declared fleet (SRS v1.1
SIM-03). SIM-01 provides the vocabulary for the observed session states.

## Method

Product revision `b05f50b`, Team 4 base `a7109d5`, Python 3.12.16, Linux x86_64.
The [expected results](../../probes/lifecycle/C3-reset-expected.md) were recorded before execution.
OpenAI Codex (GPT-6) assisted with interpreting the SRS, selecting the inputs, writing
and executing the probe, and drafting this section. The probe sends HTTP requests through
the FastAPI ASGI app to the real dispatch, cabin and control-center modules. A single
deterministic runner tick sets up a running session at simulated time 1 s.

From the repository root in the setup environment:

```bash
python -m qa.probes.lifecycle.reset_twice
```

## Results

Baseline checks from the repository root:

| Command | Actual result |
|---|---|
| `python -m pytest -q` | [671 passed, 1 skipped](../../evidence/C2-baseline-pytest.txt) |
| `python -m app.headless --scenario AT-01` | [8 s pickup, 58 s destination, 64 s door closed](../../evidence/C2-baseline-at01.txt) |
| `ruff check .` | [24 pre-existing lint diagnostics](../../evidence/C2-baseline-ruff.txt), all in Team 4's scenario probes |
| `ruff check --extend-exclude qa .` | [Clean for the product](../../evidence/C2-baseline-product-ruff.txt). Product paths were also compared with b05f50b using git diff and matched. |

The whole-repository lint result differs from SETUP §2. The baseline checkbox stays open.

| Action | Expected | Observed | Verdict |
|---|---|---|---|
| Reset a running AT-03 session (seed 3) to AT-01 (seed 7) | Accepted. Time 0, seed 7, P1 at 31, P2–P4 and G1 at 1. | HTTP 200, ok. All five positions, seed and clock matched. State PAUSED. | Pass |
| Repeat the same reset immediately while PAUSED | Same acceptance, initial positions, seed and clock. | HTTP 200, ok. All five positions, seed and clock matched again. State PAUSED. | Pass |

[Raw output for the two resets](../../evidence/C3-reset-twice.txt)

## Findings

No deviation was observed for this case.

## What we could not test, and why

This first pass covers reset from RUNNING and PAUSED. Reset from STOPPED, other lifecycle
commands, WebSocket client behaviour and browser UI are outside this run.

## Verdict on this area

Both resets restored the checked AT-01 fields. A workstream-wide verdict is pending.

## Slide notes

If this control case is needed for context, show the before/after snapshots in the raw
output. A finding for presentation has yet to be selected.
