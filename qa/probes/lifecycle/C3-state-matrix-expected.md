# C-3: Lifecycle command/state matrix

Product revision: b05f50b. Exercise each command from PAUSED, RUNNING and STOPPED
using a fresh AT-01 session for every cell. Record HTTP status, response,
state, clock, seed and cabin positions.

Expected before execution:

- START (SIM-01): from PAUSED, enter RUNNING; from RUNNING, preserve the
  current session. In both cases the next tick advances time. For START from
  STOPPED, record the response and resulting state as an observation because
  SIM-01 does not define restart semantics.
- PAUSE (SIM-01, SIM-02): from RUNNING or PAUSED, finish PAUSED with the
  clock and positions held through the next tick. For PAUSE from STOPPED,
  record the response and state as an observation.
- RESET (SIM-03): from every starting state, accept reset to AT-01 with
  seed 7 and restore time 0 and the declared five cabin positions.
- REPLAY (SIM-03, AC-002-2, D-59): from every starting state, replay the
  verified AT-01 trace, report IDENTICAL and reach STOPPED at 80 s, seed 7,
  with P1 at floor 5.
- SPEED (Team 3 runner pacing): set factor 2. Expect the command to preserve
  session state and clock immediately. One runner tick of 1 wall second
  should advance RUNNING by 2 simulated seconds. PAUSED and STOPPED should
  keep their clock and cabin positions.

HTTP codes for unspecified transitions are observations. A failed expectation
requires investigation against the cited requirement or claim before filing.
