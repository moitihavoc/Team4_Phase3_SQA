# C-3: Second optimization request while the first run is active

Reference: Team 3 commit b05f50b, api/app.py, POST /optimization/run
API documentation. DECISIONS.md D-68 describes how runs appear in
the optimization snapshot.

Setup: Start a fresh session. As OPERATOR, submit a valid GRID run
with quick=true. Expect HTTP 200 and a run ID. Confirm that this ID
appears as RUNNING in the optimization snapshot.

Action: While that first run is still active, submit the same valid
optimization request a second time.

Expected: The second request returns HTTP 409 with reason INVALID_STATE.
The optimization snapshot still contains only the first run ID.

If the first run finishes before the second request is sent, record
the attempt as inconclusive and retry with controlled timing.
