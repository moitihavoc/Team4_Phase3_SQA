# C-3: Replay a valid AT-01 trace through the HTTP API

References: SRS v1.1 SIM-03 and AC-002-2. The comparison is based on
the recorded CLI replay of the same trace at product revision b05f50b.

Setup: Start a fresh simulation session. Use the saved AT-01 trace
qa/evidence/C3-valid-replay-trace.jsonl, recorded with seed 7.

Action: As OPERATOR, submit the trace and seed 7 to POST /sim/replay.
Read GET /snapshot after the response.

Expected: The API accepts the request and reports IDENTICAL. The
snapshot matches the original run's final state: STOPPED at simulated
time 80 s, seed 7, with P1 at floor 5.
