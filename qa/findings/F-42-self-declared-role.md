# F-42 — The role is a string in the request body: any client can act as coordinator, supervisor or operator

| Field | Value |
|---|---|
| Requirement | SRS 2.3 (Medical Coordinator: "submit an **authenticated** medical transport mission"); 4.5 FRT-01 ("**Authenticate** staff"); 7.1 table ("MEDICAL and FREIGHT require a valid, recorded role authorization"); CC-04 / EMG-04 (supervisor-mediated recovery); 5.3 |
| Location | `api/commands.py:76` (`parse_role` reads `body["role"]`) and `api/commands.py:95` (`check_role` trusts it); no authentication anywhere (Team 3 D-23) |
| Severity | **Medium** — rubric: requirement partially met. Role *gating* is implemented and consistent (0 deviations in 81 role-matrix requests, `qa/evidence/C1-role-matrix.txt`), but nothing authenticates the role. Not High: SRS App. B lists "select app authentication mechanism" as an open item, and Team 3 records their choice (D-23 "no passwords"; README "real authentication … deferred by design"). |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |
| Derivation | Probe script and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Phuc. Expected result drafted with Claude Code from the cited SRS sentences before the run (`qa/probes/api/EXPECTED.md`); **review by Phuc pending** |
| Team 3 verdict | Not sent yet |

_Possible overlap: Giap (E-4) checks the README's "deferred by design" rows against the SRS. Settle at the sync._

## Summary
The caller's role is whatever string the request body contains, so any client can act as a medical coordinator, supervisor or operator. The role checks themselves are consistent, but nothing authenticates the caller, which the SRS asks for privileged medical and freight missions and for supervisor recovery.

## Steps
```bash
python qa/probes/api/f42_self_declared_role.py
```

## Input
Scenario AT-01, one client, no credentials. (1) `POST /mission {"role":"MEDICAL_COORDINATOR","mission_type":"MEDICAL","origin":2,"destination":30}`. (2) `POST /fault {"role":"OPERATOR","car_id":"P3","kind":"MOTION_SERIOUS"}`, `POST /fault/clear {"role":"MAINTAINER",…}`, `POST /recovery {"role":"SUPERVISOR","car_id":"P3"}`. (3) `POST /fire {"role":"OPERATOR","active":true}` then a hall call 12 UP.

## Expected
> SRS 2.3 / FRT-01 / 7.1: privileged missions need an authenticated, recorded authorization; CC-04: a supervisor authorizes return to service.

A client that only writes `"role": "MEDICAL_COORDINATOR"` (or `SUPERVISOR`, `OPERATOR`) is not granted the privilege.

## Actual
One client, no credential of any kind (`api/commands.py:76` reads `body["role"]`):
- `/mission` claiming MEDICAL_COORDINATOR → `200`; mission MS-0001 MEDICAL **RESERVED on P2**.
- `/fault` claiming OPERATOR → P3 FAULT_HOLD; `/fault/clear` claiming MAINTAINER; `/recovery` claiming SUPERVISOR → `200`, **P3 back in AUTO**. One client played all three roles.
- `/fire` claiming OPERATOR → fire recall; ordinary calls stay PENDING with no owner.

What works: Control Center re-checks the role against the mission type (BUILDING_STAFF asking for MEDICAL → REJECTED UNAUTHORIZED_ROLE), and every wrong or missing role is refused before reaching the simulation.

## Evidence
- `qa/evidence/F-42-self-declared-role.txt`, `qa/evidence/C1-role-matrix.txt`, `qa/evidence/C1-role-claims.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
