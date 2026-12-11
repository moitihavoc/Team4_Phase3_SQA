# C-3: START while already RUNNING

Reference: SRS v1.1 SIM-01 (controllable clock and session states).
The expected behaviour below is a test interpretation. SIM-01 does not
specify an HTTP status code for a repeated START.

Precondition: Start AT-01 with seed 7. Advance to simulated time 1 s.
Confirm RUNNING and capture the clock, seed and all five cabin positions.

Action: Send a second operator START in the same session. Read the
snapshot immediately, before advancing the runner again.

Expected: The session remains RUNNING. The clock stays at 1 s, the seed
stays 7 and the cabin positions match the pre-command snapshot.
After one more simulated second, the clock reaches 2 s.

Record the HTTP status and response body separately.
