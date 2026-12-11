# C-3: HTTP replay of a foreign trace

Reference: The Phase 3 C-3 plan calls for a foreign-trace case.
Team 3 decision D-59 describes the supported replay format.

Test interpretation: Use a small synthetic JSON event log from a
different application. Its JSON is complete and valid, but its record
structure differs from the simulator's D-59 trace format.

Setup: Start a fresh AT-03 session with seed 3. Record the session
state, simulated time, seed and all five cabin positions.

Action: As OPERATOR, submit the foreign trace to POST /sim/replay.

Expected: The API reports replay failure. GET /snapshot remains
readable, and the recorded session fields match their pre-request
values. Record the actual HTTP status and reason.
