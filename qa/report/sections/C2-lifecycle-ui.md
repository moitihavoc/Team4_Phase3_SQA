# WS-C2 — Lifecycle, live stream and UI (Nhan)

## Scope

This section records nine C-3 lifecycle cases on Team 3's Smart Elevator System. Eight cases exercised the HTTP API. One case replayed a valid trace through the command-line interface (CLI).

- Reset from RUNNING, PAUSED and STOPPED to the declared AT-01 fleet configuration (three cases, SIM-03).
- Send a second START while the simulation is RUNNING, using the session states defined in SIM-01.
- Send PAUSE while RUNNING and check the clock, cabin positions and snapshot visibility under SIM-02.
- Submit a valid passenger hall call while STOPPED and check the refusal documented in Team 3's API.
- Submit a second optimization request while the first GRID run is active and check which runs are registered.
- Replay the same valid AT-01 trace through the CLI and the HTTP API (two cases, SIM-03 and AC-002-2). Compare event-log hashes for the CLI case and verify the resulting session through the HTTP snapshot.

## Method

The product revision was `b05f50b`. The Team 4 review branch started from `a7109d5`. Seven probe scripts sent HTTP requests through the FastAPI application using the real dispatch, cabin and control-center modules. Each probe read `/snapshot` to compare the observed state with the expectation recorded before execution. The consecutive-reset probe covered two starting states. For the CLI case, Nhan recorded and replayed a trace using `app.headless`.

OpenAI Codex (GPT-6) helped derive the cases from the SRS and Team 3's API documentation and write the probes. Codex ran the baseline and the consecutive-reset probe on Linux with Python 3.12.16. Nhan ran the other six API probes and the CLI replay on Windows with Python 3.12.

| Probe or CLI case | Test setup | Expected result recorded before execution |
|---|---|---|
| Consecutive resets | Start AT-03 with seed 3, advance to 1 s, reset to AT-01 with seed 7, then repeat the reset immediately. | [Reset from RUNNING and PAUSED](../../probes/lifecycle/C3-reset-expected.md) |
| Reset from STOPPED | Run AT-01 with seed 0 to completion. Verify STOPPED at 80 s with P1 at floor 5, then reset to AT-01 with seed 7 in the same session. | [Reset from STOPPED](../../probes/lifecycle/C3-reset-from-stopped-expected.md) |
| Repeated START | Start AT-01 with seed 7. At 1 s, send START again. Read the snapshot immediately and after one more runner tick. | [START while RUNNING](../../probes/lifecycle/C3-start-while-running-expected.md) |
| PAUSE | Start AT-01 with seed 7. At 1 s, send PAUSE. Read the snapshot immediately and after one more runner tick. | [PAUSE while RUNNING](../../probes/lifecycle/C3-pause-while-running-expected.md) |
| Hall call while STOPPED | Run AT-01 with seed 0 to completion. At 80 s, submit a passenger hall call from floor 10 going UP. Compare the call lists before and after the request. | [Hall call while STOPPED](../../probes/lifecycle/C3-hall-call-while-stopped-expected.md) |
| Overlapping optimization requests | Submit a GRID run with `quick=true`. Hold the first run open, confirm its ID and RUNNING status in the snapshot, then submit the same request again. | [Second request while a run is active](../../probes/lifecycle/C3-overlapping-optimization-expected.md) |
| Valid CLI replay | Record AT-01 with seed 7 and retain its event-log SHA-256. Replay the saved trace and compare the full hash. | [Valid CLI replay](../../probes/lifecycle/C3-valid-replay-expected.md) |
| Valid HTTP replay | Start in AT-03 with seed 3. Submit the saved AT-01 trace and seed 7 to `/sim/replay`, then read `/snapshot`. | [Valid HTTP replay](../../probes/lifecycle/C3-valid-http-replay-expected.md) |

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

SIM-03 requires the operator to be able to restore a declared fleet configuration. For these cases, the expected AT-01 snapshot had simulated time 0, seed 7, P1 at floor 31, and P2, P3, P4 and G1 at floor 1. The probes also recorded the post-reset session state, which SIM-03 leaves unspecified.

| Starting state | Action | Observed result | Verdict |
|---|---|---|---|
| RUNNING | Reset AT-03 at 1 s, seed 3, to AT-01 with seed 7. | HTTP 200, `ok: true`. All five cabin positions, seed and clock matched the expectation. The session was PAUSED. | Pass |
| PAUSED | Repeat the same reset immediately after the first. | HTTP 200, `ok: true`. All five cabin positions, seed and clock matched again. The session was PAUSED. | Pass |
| STOPPED | Reset completed AT-01 at 80 s, seed 0, to AT-01 with seed 7. | HTTP 200, `ok: true`. P1 returned from floor 5 to floor 31. The other four cabins were at floor 1, the seed changed to 7 and the clock returned to 0. The session was PAUSED. | Pass |

[Run log for RUNNING and PAUSED](../../evidence/C3-reset-twice.txt) · [Run log for STOPPED](../../evidence/C3-reset-from-stopped.txt)

### Repeated START while RUNNING

SIM-01 defines the session states. For repeated START, the test expectation was that the running session would retain its clock, seed and cabin positions, then continue advancing on the next tick. The probe recorded the HTTP response separately because SIM-01 leaves the status code unspecified.

**Pass.** The second START returned HTTP 200 with `ok: true`. Immediately afterwards, the session was still RUNNING at 1.0 s with seed 7 and all five cabin positions unchanged. After one more runner tick, the clock reached 2.0 s and P1 moved from position 30.5 to 30.0. [Run log](../../evidence/C3-start-while-running.txt)

### PAUSE while RUNNING

**Pass.** The operator sent PAUSE at 1.0 s while P1 was at position 30.5. The API returned HTTP 200 with `ok: true`. The snapshot remained readable immediately after PAUSE and after one more runner tick. Both snapshots showed PAUSED at 1.0 s, with P1 at 30.5 and the other four cabins at 1.0. This matched the clock, movement and visibility expectations checked under SIM-02. [Run log](../../evidence/C3-pause-while-running.txt)

### Hall call while STOPPED

Team 3 documents HTTP 409 for a simulation refusal in `api/app.py:20`. At `b05f50b`, `SimRunner.submit` checks for STOPPED and returns `INVALID_STATE` before submitting a message to the engine (`app/runner.py:110–113`).

**Pass.** After AT-01 stopped at 80 s, a passenger requested an UP hall call from floor 10. The API returned HTTP 409 with `ok: false` and reason `INVALID_STATE`. The session remained STOPPED at 80 s. Before and after the request, the call list contained only `HC-0001`, the previously served DOWN call from floor 27. [Run log](../../evidence/C3-hall-call-while-stopped.txt)

### Second optimization request while a run is active

At `b05f50b`, Team 3's API documentation in `api/app.py` specifies HTTP 409 with `INVALID_STATE` when a second optimization request arrives during an active run. Decision D-68 describes how registered runs appear in the snapshot. The probe controlled the timing so the first run remained active throughout the second request.

**Pass.** The first GRID request returned HTTP 200 and created `RUN-0001`. The snapshot showed that run as RUNNING before the second request. The second request returned HTTP 409 with `ok: false` and reason `INVALID_STATE`. The next snapshot still contained exactly one entry, `RUN-0001`, with status RUNNING. [Run log](../../evidence/C3-overlapping-optimization.txt)

### Valid AT-01 replay through the CLI

**Pass.** Nhan recorded AT-01 with seed 7 and replayed the saved trace using `app.headless`. Both runs ended in STOPPED at 80 s. The replay reported `IDENTICAL`. The original and replayed event logs produced the same SHA-256:

`c97858644329b12c180c3a31bb9e9efb844624543477c411d9e8968b47b8f979`

This establishes a valid-trace control for SIM-03 and AC-002-2 on the tested Windows environment. [Saved trace](../../evidence/C3-valid-replay-trace.jsonl) · [Original run](../../evidence/C3-valid-replay-original.txt) · [CLI replay output](../../evidence/C3-valid-replay-result.txt)

### Valid AT-01 replay through the HTTP API

**Pass.** The session started in AT-03, PAUSED at 0 s with seed 3 and P1 at floor 36. The operator submitted the saved AT-01 trace with seed 7 to `POST /sim/replay`. The API returned HTTP 200 with `ok: true` and `id: "IDENTICAL"`.

A subsequent `GET /snapshot` showed STOPPED at 80 s with seed 7, P1 at floor 5 and the other four cabins at floor 1. The final clock, session state and P1 position matched the CLI run. The change from the initial AT-03 snapshot also confirmed that the replay result was visible through the HTTP API. [HTTP replay log](../../evidence/C3-valid-http-replay.txt) · [CLI replay output](../../evidence/C3-valid-replay-result.txt)

### Reproduction commands

Run each command from the repository root with the project Python environment active.

| Case | Command |
|---|---|
| Reset from RUNNING and PAUSED | `python -m qa.probes.lifecycle.reset_twice` |
| Reset from STOPPED | `python -m qa.probes.lifecycle.reset_from_stopped` |
| Repeated START while RUNNING | `python -m qa.probes.lifecycle.start_while_running` |
| PAUSE while RUNNING | `python -m qa.probes.lifecycle.pause_while_running` |
| Hall call while STOPPED | `python -m qa.probes.lifecycle.hall_call_while_stopped` |
| Second optimization request while a run is active | `python -m qa.probes.lifecycle.overlapping_optimization` |
| Replay the saved AT-01 trace through the CLI | `python -m app.headless --replay qa/evidence/C3-valid-replay-trace.jsonl` |
| Replay the saved AT-01 trace through the HTTP API | `python -m qa.probes.lifecycle.valid_http_replay` |

## Findings

All nine cases matched their recorded expectations. No finding was filed for these cases.

## What we could not test, and why

The PAUSE probe sampled the clock, cabin positions and session state. Door transitions and scheduled event execution during PAUSE remain unverified because the probe did not observe those events.

Coverage in STOPPED includes reset and one valid passenger hall call. Other command/state combinations remain pending. Replay coverage used one valid AT-01 trace through both the CLI and the HTTP API. Replay with truncated, edited or foreign traces remains pending. WebSocket behaviour (C-4) and browser UI testing (C-5) are also pending.

## Verdict on this area

Reset restored the declared AT-01 cabin positions, seed and clock from all three session states. During RUNNING, a repeated START preserved the session and PAUSE held the clock and cabin positions steady. The rejected hall call left the existing call list unchanged, and the rejected optimization request left only the original run registered. For valid replay, the CLI reproduced the original event-log hash and the HTTP API exposed the expected final AT-01 state.

## Slide notes

For a reset example, show the snapshots immediately before and after resetting the completed AT-01 session. Before reset, the session was STOPPED at 80 s with P1 at floor 5. After reset, it was PAUSED at 0 s with P1 back at floor 31. This is a passing control case. A finding for the WS-C2 presentation has yet to be selected. [Evidence for the slide](../../evidence/C3-reset-from-stopped.txt)