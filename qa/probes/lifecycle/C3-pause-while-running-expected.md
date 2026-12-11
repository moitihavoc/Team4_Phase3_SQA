# C-3: PAUSE while RUNNING

Reference: SRS v1.1 SIM-02. While PAUSED, simulated time and movement
must not advance, and the current state must remain visible.

Precondition: Start AT-01 with seed 7 and advance to simulated time 1 s.
Confirm RUNNING and record the clock and all five cabin positions.

Action: Send one operator PAUSE request. Read the snapshot immediately,
then advance the runner by one wall-clock second and read it again.

Expected: Both snapshots are readable and show PAUSED at simulated time
1 s. All five cabin positions match their positions before PAUSE.
Record the HTTP status and response body for the command.
