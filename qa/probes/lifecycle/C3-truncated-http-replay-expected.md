# C-3: HTTP replay of an incomplete AT-01 trace

Reference: SRS SIM-03 covers replay of a saved trace. The Phase 3 C-3 plan
also calls for testing a truncated trace. The expectations below are the
review team's interpretation for incomplete input.

Setup: Keep the verified AT-01 trace unchanged. Use a separate copy cut
short within a record. Start a fresh AT-03 session with seed 3 and record
its state, clock, seed and cabin positions.

Action: As OPERATOR, submit the incomplete copy to POST /sim/replay.

Expected: The API reports that replay failed. A subsequent GET /snapshot
remains readable and shows the same state, clock, seed and cabin positions
as before the request. Record the actual HTTP status and response body.
