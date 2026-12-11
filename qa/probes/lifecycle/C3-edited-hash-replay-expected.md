# C-3: HTTP replay of a valid trace with an edited footer hash

Reference: Team 3 DECISIONS.md, D-59, line 92 at b05f50b
(SIM-03, LOG-02). Replay compares the computed event-log SHA-256
with the saved footer hash and reports IDENTICAL or DIFFERENT.

Control: The original AT-01 trace with seed 7 reported IDENTICAL.

Input: Use a separate copy of that trace. Change one hexadecimal
character in the footer's log_sha256 to a different hexadecimal
character. Keep the hash length at 64 and preserve every other field.

Action: As OPERATOR, submit the edited trace and seed 7 to POST /sim/replay.

Expected: Replay reports DIFFERENT. Record the HTTP status and response
body. The verdict for D-59 depends on the reported hash comparison.
