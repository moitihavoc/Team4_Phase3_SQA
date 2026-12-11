# C-3: Valid hall call after the simulation has stopped

Reference: Team 3 API documentation in api/app.py:20 at b05f50b.
The STOPPED guard is in app/runner.py:110-113. SIM-01 defines the session
state; the HTTP status and rejection reason come from Team 3's API claim.

Precondition: Run AT-01 with seed 0 to completion. Confirm STOPPED at
simulated time 80 s and record the current hall calls.

Action: Submit one valid hall call from floor 10 in the UP direction
using the role permitted for a hall call. Read the snapshot again.

Expected: HTTP 409, ok=false, reason=INVALID_STATE. The session remains
STOPPED at 80 s and the hall-call list is unchanged.
