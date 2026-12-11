# C-3: Replay a valid AT-01 trace

References: SRS v1.1 SIM-03 and AC-002-2.

Setup: Run AT-01 with seed 7 to completion and save its event trace.
Record the original run's event-log SHA-256.

Action: Replay the saved trace from the same initial configuration
using its recorded seed.

Expected: Replay reports IDENTICAL. The replayed event-log SHA-256
matches the original run's SHA-256.
