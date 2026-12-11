# C-3: Reset from STOPPED

Requirement: SRS SIM-03. The operator can reset the simulator to a declared initial fleet configuration.

Precondition: Run AT-01 with seed 0 to completion. Confirm the snapshot shows STOPPED and simulated time is greater than zero.

Action: As the operator, reset to AT-01 with seed 7.

Expected before execution: The reset is accepted. The next snapshot shows time 0, seed 7, P1 at floor 31, and P2, P3, P4 and G1 at floor 1. Record the resulting session state separately because SIM-03 does not specify it.
