# C-5 — Browser UI checks

Product revision: `b05f50b`. The following are the review team's expectations for the C-5 browser checks.

| Case | Action | Expected observation |
|---|---|---|
| Narrow viewport | Open the Simulation tab at 375 CSS pixels wide. Try to reach and use the lifecycle controls. | The labels remain readable and the controls can be reached and activated. Record any clipping or overlap that prevents use. |
| Rapid clicks | As OPERATOR, click Start twice quickly in the same session. | The session continues advancing. The second click does not reset the clock or create a second visible session. |
| Stale state after reset | Start AT-01, let the clock advance and P1 move, then reset to AT-01 with seed 7. | Once the reset snapshot arrives, the UI shows time 0, seed 7 and P1 at floor 31. The old running state does not reappear. |
| Enabled controls | Compare the controls available to a passenger and an operator. Record the role, session state, control and visible response for any discrepancy. | The UI communicates which actions the current role can perform. An unavailable action does not appear to succeed. |

Capture a screenshot for each issue and record the steps that reproduce it.
