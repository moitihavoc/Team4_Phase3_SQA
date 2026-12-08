# Findings register

One row per finding file in this folder; each owner adds their own rows in their PR. IDs come from
each stream's block (Felix F-01–19, Hien F-20–39, Phuc F-40–49, Nhan F-50–59, Cuong F-60–79,
Giap F-80–99). Duplicates are settled at the syncs; Felix sends the filed list to Team 3.

Status: `Draft` → `Checked` (second person reproduced it) → `Filed` → `Sent to Team 3` →
`Confirmed` / `Disputed`. Also `Duplicate of F-xx`, `Withdrawn`.

| ID | Title | Severity | Requirement | Owner | Checker | Status |
|---|---|---|---|---|---|---|
| [F-40](F-40-negative-weight-hides-overload.md) | A negative passenger weight hides an overload: the car departs with 1120 kg aboard | Critical | SRS 7.5, SEN-03, CB-02, SEN-06 | Phuc | Nhan | Draft |
| [F-41](F-41-infinite-load-breaks-snapshot.md) | Two finite weights sum to inf: GET /snapshot 500, UI stream stops rendering | Medium | `api/commands.py` claim; UI-01, UI-05 | Phuc | Nhan | Draft |
| [F-42](F-42-self-declared-role.md) | Role is a body string: any client acts as coordinator / supervisor / operator | Medium | SRS 2.3, FRT-01, 7.1, CC-04, 5.3 (App. B open item) | Phuc | Nhan | Draft |
| [F-43](F-43-door-any-car.md) | /door accepted for any car from any client; a serving car is held a minute | Medium | PROJECT_PLAN REST table; DOOR-03 | Phuc | Nhan | Draft |
| [F-44](F-44-unknown-car-accepted.md) | car_id never validated: commands for non-existent cars answer ok; anonymous alarm for "P9" | Medium | SRS 7.7, SEN-01; UI-02 rule | Phuc | Nhan | Draft |
| [F-45](F-45-replay-any-path.md) | /sim/replay opens any server path; a named pipe blocks the request forever | Medium | D-59, SIM-03; `api/app.py` claim | Phuc | Nhan | Draft |
