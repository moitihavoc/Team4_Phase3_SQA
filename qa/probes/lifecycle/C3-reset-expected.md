# C-3 first case — two consecutive operator resets

Recorded before executing the checks. Product revision: b05f50b.

## Setup controls

- Team 4 SETUP §2: 671 tests pass, one skipped, Ruff clean.
- SRS AT-01 and Team 3 README: P1 serves the hall call at 8 s, reaches destination 5 at 58 s and closes its doors there at 64 s.

## Test oracle

SRS v1.1 SIM-03 says the operator can restore a declared initial fleet configuration.
For each of two consecutive resets to AT-01 with seed 7, expect an accepted response
and a snapshot at simulated time zero with P1 on floor 31 and P2, P3, P4 and G1 on
floor 1. The floor oracle comes from the AT-01 declaration in
scenarios/acceptance.py (_at01_fleet), independently of the reset handler.
The snapshot should show the requested seed both times. Record the session state
(SIM-01) as an observation; SIM-03 does not specify the post-reset state.

Use the HTTP API with real simulation modules. Begin in AT-03 with a different seed
and fleet. Start it as operator and advance one runner tick of 1 s to establish a
nonzero clock. A reset that does nothing cannot pass. Read GET /snapshot after each
POST /sim/reset. Do not start the clock between resets.

Derivation: OpenAI Codex (GPT-6) assisted with interpreting SIM-03, choosing the
contrasting starting scenario, writing the oracle and implementing the probe.
