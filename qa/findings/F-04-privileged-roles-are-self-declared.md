# F-04 — Privileged missions and recovery accept any caller who types the right role

> **Duplicate of [F-42](F-42-self-declared-role.md) (Phuc, WS-C1)**, settled 11 Dec: F-42 has the per-endpoint breadth and keeps the report entry. We accept F-42's **Medium** (App. B leaves the authentication mechanism open; Team 3 documents D-23). This file stays as WS-A's requirement trace for FRT-01 / CC-01.

| Field | Value |
|---|---|
| Requirement | FRT-01 ("Authenticate staff"), 2.3 ("Submit an **authenticated** medical transport mission"), 5.3, 7.1 table ("valid, recorded role authorization"), CC-01 |
| Location | `api/commands.py:76` (role read from the request body, `ROLE_KEY`) and `api/commands.py:98` (only checked against the allowed role list); D-23 / D-53 in `DECISIONS.md` |
| Severity | **High** — FRT-01 belongs to a High-priority feature (4.5) and its first verb, *authenticate*, is not implemented. Appendix B leaves the *mechanism* open, not the requirement; README lists real authentication as "deferred by design", which the SRS does not allow. |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix — requirement verdict. Per-endpoint breadth (every POST, wrong / missing / unknown role): WS-C1 / Phuc, to be merged at the sync. |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing (_Felix, date_). |
| Team 3 verdict | See F-42 |

## Summary
The API decides who a caller is from the `role` string in the JSON body. Any client that types `MEDICAL_COORDINATOR`, `BUILDING_STAFF`, `OPERATOR` or `SUPERVISOR` can request medical or freight missions, inject faults or return a car to service. The SRS requires authentication for these roles.

## Steps
```bash
python qa/probes/conformance/f04_privileged_roles_are_self_declared.py
```

## Input
One anonymous HTTP client (no header, cookie, token or password) against `create_app(SimRunner(real modules, 'DEMO'))`: POST `/mission` MEDICAL 2→30 as PASSENGER, then as MEDICAL_COORDINATOR; POST `/mission` FREIGHT 1→30, steel 400 kg, as BUILDING_STAFF; POST `/fault` P2 MOTION_SERIOUS as OPERATOR; POST `/recovery` P2 as SUPERVISOR.

## Expected
The system establishes who is calling before it accepts a MEDICAL or FREIGHT mission, a fault injection or a return-to-service; a caller who merely *claims* a role is refused.

## Actual
`role=PASSENGER` → 403 (logged in `/audit`). The same client with `role=MEDICAL_COORDINATOR` → **200** (medical mission accepted), `BUILDING_STAFF` → **200** (freight accepted), `OPERATOR` on `/fault` → **200**, `SUPERVISOR` on `/recovery` → **200**. The role is read from the body (`api/commands.py`, `ROLE_KEY`); D-23: "Role chosen in the UI … No passwords".

## Evidence
- `qa/evidence/F-04-probe-output.txt`

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
