# WS-C2 — Lifecycle, live stream and UI (Nhan)

## Scope

This section reports the completed C-3 lifecycle tests on Team 3's Smart Elevator System at product revision `b05f50b`. Twelve individual cases passed. A separate matrix exercised five lifecycle commands from all three simulation states and produced 13 passes, two observations and zero failures. Several matrix cells repeat individual cases, so the two sets of results are reported separately.

| Individual test area | Cases | Requirement or claim |
|---|---:|---|
| Reset from RUNNING, PAUSED and STOPPED | 3 | SIM-03, restoration of a declared initial fleet |
| Repeated START while RUNNING | 1 | SIM-01, interpreted for a repeated START |
| PAUSE while RUNNING | 1 | SIM-02, clock, movement and state visibility |
| Passenger hall call while STOPPED | 1 | Team 3's documented API refusal |
| Second optimization request during an active run | 1 | Team 3's documented API refusal and the D-68 snapshot format |
| Valid AT-01 replay through the CLI and HTTP API | 2 | SIM-03 and AC-002-2 |
| HTTP replay of a truncated trace | 1 | C-3 plan and the recorded expectation for incomplete input |
| HTTP replay with an edited footer hash | 1 | D-59, comparison of the computed and stored event-log hashes |
| HTTP replay of a foreign trace | 1 | C-3 plan and the D-59 trace format |

## Method

The Team 4 review branch started from `a7109d5`. The individual cases comprised eleven HTTP cases and one CLI case. Ten HTTP scripts covered eleven cases because the consecutive-reset script exercised two starting states. An additional script ran the command/state matrix using a fresh AT-01 session for each cell.

The HTTP probes sent requests through the FastAPI application using the real dispatch, cabin and control-center modules. They compared the response with an expectation recorded before execution and read `/snapshot` when the case required a state comparison. For the CLI case, Nhan recorded and replayed a trace using `app.headless`.

OpenAI Codex (GPT-6) helped derive the cases from the SRS, Team 3's documentation and the Phase 3 plan, and helped write the probes. Codex ran the baseline and the consecutive-reset probe on Linux with Python 3.12.16. Nhan ran the other nine individual HTTP probes, the CLI replay and the state matrix on Windows with Python 3.12.

| Probe or CLI case | Test setup | Expected result recorded before execution |
|---|---|---|
| Consecutive resets | Start AT-03 with seed 3, advance to 1 s, reset to AT-01 with seed 7, then repeat the reset immediately. | [Reset from RUNNING and PAUSED](../../probes/lifecycle/C3-reset-expected.md) |
| Reset from STOPPED | Run AT-01 with seed 0 to completion. Verify STOPPED at 80 s with P1 at floor 5, then reset to AT-01 with seed 7. | [Reset from STOPPED](../../probes/lifecycle/C3-reset-from-stopped-expected.md) |
| Repeated START | Start AT-01 with seed 7. At 1 s, send START again. Read the snapshot immediately and after one more runner tick. | [START while RUNNING](../../probes/lifecycle/C3-start-while-running-expected.md) |
| PAUSE | Start AT-01 with seed 7. At 1 s, send PAUSE. Read the snapshot immediately and after one more runner tick. | [PAUSE while RUNNING](../../probes/lifecycle/C3-pause-while-running-expected.md) |
| Hall call while STOPPED | Run AT-01 with seed 0 to completion. Request an UP hall call from floor 10 and compare the call lists before and after the request. | [Hall call while STOPPED](../../probes/lifecycle/C3-hall-call-while-stopped-expected.md) |
| Overlapping optimization requests | Submit a GRID run with `quick=true`. Hold it open, confirm its ID and RUNNING status, then submit the same request again. | [Second request while a run is active](../../probes/lifecycle/C3-overlapping-optimization-expected.md) |
| Valid CLI replay | Record AT-01 with seed 7. Replay the saved trace and compare the full event-log SHA-256. | [Valid CLI replay](../../probes/lifecycle/C3-valid-replay-expected.md) |
| Valid HTTP replay | Start in AT-03 with seed 3. Submit the verified AT-01 trace and seed 7 to `/sim/replay`, then read `/snapshot`. | [Valid HTTP replay](../../probes/lifecycle/C3-valid-http-replay-expected.md) |
| Truncated HTTP replay | Submit a copy of the AT-01 trace with its final `}` removed. Compare the session state, clock, seed and cabin positions before and after the request. | [Truncated HTTP replay](../../probes/lifecycle/C3-truncated-http-replay-expected.md) |
| HTTP replay with an edited hash | Change one hexadecimal character in `log_sha256`. Confirm that the copy differs from the verified trace by exactly one byte, then replay it. | [Edited footer hash](../../probes/lifecycle/C3-edited-hash-replay-expected.md) |
| Foreign HTTP replay | Submit a complete JSON inventory event with a record structure outside the D-59 trace format. Compare the session fields before and after the request. | [Foreign HTTP replay](../../probes/lifecycle/C3-foreign-http-replay-expected.md) |
| Command/state matrix | Exercise START, PAUSE, RESET, REPLAY and SPEED independently from PAUSED, RUNNING and STOPPED. Capture the response and the snapshots before the command, after it and after one runner tick. | [State matrix expectations](../../probes/lifecycle/C3-state-matrix-expected.md) |

## Results

### Baseline

| Command | Observed result |
|---|---|
| `python -m pytest -q` | 671 passed, 1 skipped. [Test output](../../evidence/C2-baseline-pytest.txt) |
| `python -m app.headless --scenario AT-01` | P1 served the hall call at 8 s, reached the destination at 58 s and closed its doors there at 64 s. [Scenario output](../../evidence/C2-baseline-at01.txt) |
| `ruff check .` | Ruff reported 24 pre-existing lint diagnostics, all in Team 4's scenario probes. [Repository lint output](../../evidence/C2-baseline-ruff.txt) |
| `ruff check --extend-exclude qa .` | Ruff passed on the product files. A separate `git diff` confirmed that the product files matched `b05f50b`. [Product lint output](../../evidence/C2-baseline-product-ruff.txt) |

The whole-repository lint result differs from the expectation in `SETUP.md` §2, so the baseline checkbox remains open. The targeted Ruff check for `foreign_http_replay.py` and `state_matrix.py` passed.

### Reset from RUNNING, PAUSED and STOPPED

SIM-03 requires the operator to be able to restore a declared fleet configuration. For AT-01, the expected snapshot had simulated time 0, seed 7, P1 at floor 31, and P2, P3, P4 and G1 at floor 1. The probes also recorded the resulting session state, which SIM-03 leaves unspecified.

| Starting state | Action | Observed result | Verdict |
|---|---|---|---|
| RUNNING | Reset AT-03 at 1 s, seed 3, to AT-01 with seed 7. | HTTP 200, `ok: true`. All five positions, seed and clock matched. The session was PAUSED. | Pass |
| PAUSED | Repeat the reset immediately after the first. | HTTP 200, `ok: true`. All five positions, seed and clock matched again. The session was PAUSED. | Pass |
| STOPPED | Reset completed AT-01 at 80 s, seed 0, to AT-01 with seed 7. | HTTP 200, `ok: true`. P1 returned from floor 5 to floor 31. The other four cabins were at floor 1, the seed changed to 7 and the clock returned to 0. The session was PAUSED. | Pass |

[Run log for RUNNING and PAUSED](../../evidence/C3-reset-twice.txt) · [Run log for STOPPED](../../evidence/C3-reset-from-stopped.txt)

### Repeated START and PAUSE while RUNNING

| Case | Expected and observed behaviour | Verdict |
|---|---|---|
| Repeated START | The expected behaviour was to preserve the current session and continue on the next tick. The second START returned HTTP 200 with `ok: true`. The session remained RUNNING at 1.0 s, seed 7, with all five positions unchanged. After one more tick, time reached 2.0 s and P1 moved from 30.5 to 30.0. SIM-01 leaves the HTTP code unspecified. [Run log](../../evidence/C3-start-while-running.txt) | Pass |
| PAUSE | The operator sent PAUSE at 1.0 s while P1 was at 30.5. The API returned HTTP 200 with `ok: true`. Both immediately afterwards and after one further tick, the snapshot was readable and showed PAUSED at 1.0 s, P1 at 30.5 and the other four cabins at 1.0. [Run log](../../evidence/C3-pause-while-running.txt) | Pass |

### Refused requests and their effect on existing records

**Passenger hall call while STOPPED — Pass.** Team 3 documents HTTP 409 for a simulation refusal in `api/app.py:20`. At `b05f50b`, `SimRunner.submit` returns `INVALID_STATE` when the session is STOPPED (`app/runner.py:110–113`). After AT-01 stopped at 80 s, a passenger requested an UP hall call from floor 10. The API returned HTTP 409 with `ok: false` and reason `INVALID_STATE`. The session remained STOPPED at 80 s. Both snapshots contained only `HC-0001`, the previously served DOWN call from floor 27. [Run log](../../evidence/C3-hall-call-while-stopped.txt)

**Second optimization request — Pass.** Team 3 documents HTTP 409 with `INVALID_STATE` for a second request during an active optimization run. Decision D-68 describes the registered runs in the snapshot. The first GRID request returned HTTP 200 and created `RUN-0001`. The probe confirmed that run was still RUNNING before sending the second request. The second request returned HTTP 409 with `ok: false` and reason `INVALID_STATE`. The snapshot continued to list only `RUN-0001`, still RUNNING. [Run log](../../evidence/C3-overlapping-optimization.txt)

### Valid CLI replay

**Pass.** Nhan recorded AT-01 with seed 7 and replayed the saved trace using `app.headless`. Both runs ended in STOPPED at 80 s. The replay reported `IDENTICAL`. The original and replayed event logs produced the same SHA-256:

`c97858644329b12c180c3a31bb9e9efb844624543477c411d9e8968b47b8f979`

This run provides the valid-trace control for SIM-03 and AC-002-2 on the tested Windows environment. [Saved trace](../../evidence/C3-valid-replay-trace.jsonl) · [Original run](../../evidence/C3-valid-replay-original.txt) · [CLI replay output](../../evidence/C3-valid-replay-result.txt)

### HTTP replay with four trace inputs

| Input | API response | Observation | Verdict |
|---|---|---|---|
| Verified AT-01 trace, seed 7 | HTTP 200, `ok: true`, `id: "IDENTICAL"` | The initial AT-03 session was PAUSED at 0 s, seed 3, with P1 at floor 36. After replay, the snapshot showed STOPPED at 80 s, seed 7, P1 at floor 5 and the other four cabins at floor 1. The final clock, state and P1 position matched the CLI run. [Run log](../../evidence/C3-valid-http-replay.txt) | Pass |
| Truncated AT-01 trace | HTTP 409, `ok: false`, `reason: "UNKNOWN_ID"` | The verified trace was 304 bytes. Its 301-byte copy had trailing whitespace and the final `}` removed. After refusal, the observed AT-03 session fields matched the pre-request snapshot. [Input](../../evidence/C3-truncated-replay-trace.jsonl) · [Run log](../../evidence/C3-truncated-http-replay.txt) | Pass |
| Valid AT-01 structure with one edited footer hash character | HTTP 200, `ok: true`, `id: "DIFFERENT"` | Only the first character of `log_sha256` changed, from `c` to `0`. A byte comparison confirmed a one-byte difference. Replay completed and reported the mismatch specified by D-59. [Input](../../evidence/C3-edited-hash-replay-trace.jsonl) · [Run log](../../evidence/C3-edited-hash-replay.txt) | Pass |
| Complete JSON event from a synthetic inventory application | HTTP 409, `ok: false`, `id: null`, `reason: "UNKNOWN_ID"` | The file parsed as JSON and contained an `item_received` event with quantity 2. Its record structure differed from the D-59 trace format. After refusal, the observed AT-03 session fields matched the pre-request snapshot. [Input](../../evidence/C3-foreign-replay.jsonl) · [Run log](../../evidence/C3-foreign-http-replay.txt) | Pass |

For both rejected traces, the snapshot remained readable and showed PAUSED at 0 s with seed 3. All five cabin positions stayed the same: P1 at 36, P2 at 12, P3 at 5, P4 at 28 and G1 at 3. The recorded expectation for these two cases was rejection with preservation of those fields. `UNKNOWN_ID` was the observed refusal reason.

### Lifecycle commands across simulation states

The matrix used a fresh runner for each of the 15 cells. `PASS` means the observed response and state matched the recorded expectation. `OBSERVED` means the test recorded the response and state without assigning a pass/fail verdict to an unspecified transition.

| Command | From PAUSED | From RUNNING | From STOPPED |
|---|---|---|---|
| START | PASS | PASS | OBSERVED |
| PAUSE | PASS | PASS | OBSERVED |
| RESET | PASS | PASS | PASS |
| REPLAY with verified AT-01 trace | PASS | PASS | PASS |
| SPEED with factor 2 | PASS | PASS | PASS |

**Matrix result: 13 PASS, 2 OBSERVED, 0 FAIL.** The two observation-only cells are START and PAUSE from STOPPED. The recorded expectations did not assign restart or pause semantics to these transitions.

The SPEED case also checked the effect on the next tick. From RUNNING at 1.0 s, a runner tick of one wall-clock second advanced the simulation to 3.0 s and moved P1 from 30.5 to 29.5. From PAUSED and STOPPED, the clock and positions held through the next tick. [Matrix expectations](../../probes/lifecycle/C3-state-matrix-expected.md) · [Full per-cell output](../../evidence/C3-state-matrix.txt)

### Reproduction commands

Run each command from the repository root with the project Python environment active. The CLI and HTTP replay cases use the evidence files linked above.

| Case | Command |
|---|---|
| Reset from RUNNING and PAUSED | `python -m qa.probes.lifecycle.reset_twice` |
| Reset from STOPPED | `python -m qa.probes.lifecycle.reset_from_stopped` |
| Repeated START while RUNNING | `python -m qa.probes.lifecycle.start_while_running` |
| PAUSE while RUNNING | `python -m qa.probes.lifecycle.pause_while_running` |
| Hall call while STOPPED | `python -m qa.probes.lifecycle.hall_call_while_stopped` |
| Second optimization request while a run is active | `python -m qa.probes.lifecycle.overlapping_optimization` |
| Replay the verified AT-01 trace through the CLI | `python -m app.headless --replay qa/evidence/C3-valid-replay-trace.jsonl` |
| Replay the verified trace through HTTP | `python -m qa.probes.lifecycle.valid_http_replay` |
| Submit the truncated trace through HTTP | `python -m qa.probes.lifecycle.truncated_http_replay` |
| Replay the trace with an edited footer hash | `python -m qa.probes.lifecycle.edited_hash_replay` |
| Submit the foreign trace through HTTP | `python -m qa.probes.lifecycle.foreign_http_replay` |
| Run the 15-cell command/state matrix | `python -m qa.probes.lifecycle.state_matrix` |

## Findings

All twelve individual cases matched their recorded expectations. The matrix produced zero failures. No C-3 finding was filed. The two observation-only cells remain documented in the matrix evidence.

## What we could not test, and why

The PAUSE probe sampled the clock, cabin positions and session state. It did not instrument door transitions or scheduled event execution, so those parts of SIM-02 remain unverified.

The foreign-trace result applies to the inventory JSON fixture used here. The edited-trace result applies to the one-character footer change. The state matrix covers five lifecycle controls in three simulation states. WebSocket behaviour (C-4) and browser UI testing (C-5) remain pending.

## Verdict on this area

C-3 testing is complete for the lifecycle cases and command/state matrix described above. Reset restored the declared AT-01 configuration from all three states. The two request-refusal cases preserved the existing call and optimization records. Replay distinguished a verified trace, a parseable trace with a mismatched hash, and inputs it could not replay. No observed result contradicted a recorded C-3 expectation.

## Slide notes

The replay cases provide a compact visual comparison: the original trace returned HTTP 200 with `IDENTICAL`, changing one hash character returned HTTP 200 with `DIFFERENT`, and the truncated and foreign traces returned HTTP 409 while preserving the observed session fields. These are passing control cases. Selection of a finding for the full WS-C2 presentation remains pending until C-4 and C-5 are tested.