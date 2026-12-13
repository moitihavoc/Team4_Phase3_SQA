# Findings register

One row per finding file in this folder; each owner adds their own rows in their PR. IDs come from
each stream's block (Felix F-01–19, Hien F-20–39, Phuc F-40–49, Nhan F-50–59, Cuong F-60–79,
Giap F-80–99). Duplicates are settled at the syncs. Each finding goes to Team 3 as soon as it is
*Checked*; their verdict is due Thu 10 Dec 18:00 (Felix coordinates).

Status: `Draft` → `Checked` (second person reproduced it) → `Filed` → `Sent to Team 3` →
`Confirmed` / `Disputed`. Also `Duplicate of F-xx`, `Withdrawn`.

| ID | Title | Severity | Requirement | Location | Owner | Checker | Status | Team 3 verdict |
|---|---|---|---|---|---|---|---|---|
| [F-20](F-20-no-eligible-car-not-reported.md) | All passenger cars out of service: a Hall Call waits PENDING with no no-eligible-car report (NO_ELIGIBLE_CAR never raised) | Medium | CC-02, SIM-05 | `dispatch/controller.py:467` (`_plan`); `contracts/enums.py:172` | Hien | Phuc | Draft | Not sent |
| [F-21](F-21-repeated-obstruction-no-limit.md) | Repeated door obstruction holds the car and its owned call indefinitely; SRS has no retry / reassignment rule | Low (SRS gap) | DOOR-04, 7.5, DC-06 (SRS silent) | SRS §7.4-7.5; `cabin/cabin.py:716-720`; `dispatch/controller.py:429-432` | Hien | Phuc | Draft | Not sent |
| [F-40](F-40-negative-weight-hides-overload.md) | A negative passenger weight hides an overload: the car departs with 1120 kg aboard | Critical | SRS 7.5, SEN-03, CB-02, SEN-06 | `cabin/cabin.py:654` (`_on_board`), `:227` (`load_kg`) | Phuc | Nhan | Draft | Not sent |
| [F-41](F-41-infinite-load-breaks-snapshot.md) | Two finite weights sum to inf: GET /snapshot 500, UI stream stops rendering | Medium | `api/commands.py` claim; UI-01, UI-05 | `cabin/cabin.py:654`, `:227`; `api/app.py:96`, `:120` | Phuc | Nhan | Draft | Not sent |
| [F-42](F-42-self-declared-role.md) | Role is a body string: any client acts as coordinator / supervisor / operator | Medium | SRS 2.3, FRT-01, 7.1, CC-04, 5.3 (App. B open item) | `api/commands.py:76` (`parse_role`), `:95` (`check_role`) | Phuc | Nhan | Draft | Not sent |
| [F-43](F-43-door-any-car.md) | /door accepted for any car from any client; a serving car is held a minute | Medium | PROJECT_PLAN REST table; DOOR-03 | `contracts/ui.py:249`; `contracts/messages.py:185` (`DoorRequest`) | Phuc | Nhan | Draft | Not sent |
| [F-44](F-44-unknown-car-accepted.md) | car_id never validated: commands for non-existent cars answer ok; anonymous alarm for "P9" | Medium | SRS 7.7, SEN-01; UI-02 rule | `api/commands.py:118` (`build_message`); `app/runner.py:110` (`submit`) | Phuc | Nhan | Draft | Not sent |
| [F-45](F-45-replay-any-path.md) | /sim/replay opens any server path; a named pipe blocks the request forever | Medium | D-59, SIM-03; `api/app.py` claim | `app/runner.py:138`; `app/replay.py:13`; `api/app.py:197` | Phuc | Nhan | Draft | Not sent |
| [F-60](F-60-age-limit-has-no-effect.md) | AGE_LIMIT has no effect, and the DC-06 test cannot tell | Low | DC-06, NFR-03 | `dispatch/controller.py:431` | Cuong | Nhan | Draft | Not sent |
| [F-61](F-61-approval-never-recorded.md) | Stored optimization record never contains the approval decision | Medium | NFR-06, LOG-04 | `optimization/report.py:369` | Cuong | Nhan | Draft | Not sent |
| [F-62](F-62-log-metrics-values-unchecked.md) | P95, maximum, medical and freight times can be wrong unnoticed | Low | LOG-03, NFR-03 | `tests/engine/test_requirements.py:239` | Cuong | Nhan | Draft | Not sent |
| [F-63](F-63-ui-requirements-untested.md) | "All 89 IDs covered", but UI code never runs and the UI-02 test checks something else | Medium | README claim; UI-02 | `tests/control_center/test_api.py:389` | Cuong | Nhan | Draft | Not sent |
| [F-64](F-64-constants-no-test-pins.md) | Five agreed constants can change unnoticed | Low | D-07, D-10, D-31, D-35, D-76 | `contracts/config.py:46`, `:56`, `:80`, `:81`, `:90` | Cuong | Nhan | Draft | Not sent |
| [F-65](F-65-rules-without-a-test.md) | Five rules, two of them safety guards, can be deleted unnoticed | Low | EMG-02, DOOR-05, SEN-05, CC-04, SEN-01, DC-05 | `cabin/cabin.py:520`, `:779`, `:324`; `control_center/permissions.py:39`; `dispatch/controller.py:463` | Cuong | Nhan | Draft | Not sent |
| [F-66](F-66-test-without-assertion.md) | The D-60 fallback test never reaches its assertion | Low | D-60 | `tests/engine/test_app.py:44` | Cuong | Nhan | Draft | Not sent |
| [F-67](F-67-obstruction-raises-no-alert.md) | A door obstruction raises no alert | Medium | SRS 7.5 | `cabin/cabin.py:716` | Cuong | Nhan | Draft | Not sent |
| [F-01](F-01-door-opens-with-invalid-door-zone-sensor.md) | Doors open on request while the position / door-zone sensor is faulted | High | DOOR-02, SAF-02, SEN-02 | `cabin/cabin.py:517-521`, `:324` | Felix | Hien | Draft | Not sent |
| [F-02](F-02-wear-penalty-overrides-earliest-eta.md) | Wear-leveling penalty dispatches a car with a later pickup ETA | Medium | DC-05, AC-005-2; D-78 | `dispatch/controller.py:484-493` | Felix | Hien | Draft | Not sent |
| [F-03](F-03-maintenance-exit-skips-readiness-checks.md) | Car returns from MAINTENANCE to AUTO without readiness checks | Medium | EMG-04, CC-04; D-09 | `cabin/cabin.py:741-742` | Felix | Hien | Draft | Not sent |
| [F-04](F-04-privileged-roles-are-self-declared.md) | Privileged missions and recovery accept any caller who claims the role | — | FRT-01, 2.3, 5.3, 7.1, CC-01 | `api/commands.py:76`, `:98` | Felix | Hien | Duplicate of F-42 | Not sent |
| [F-05](F-05-requirement-named-in-test-but-not-verified.md) | "All 89 IDs covered": for seven IDs the named test cannot fail on the requirement | Medium | README claim; DC-05, DOOR-02, SAF-02, EMG-04, CC-04, CC-02, LOG-01 | tests (see file); `README.md:53,214` | Felix | Hien | Draft | Not sent |
| [F-06](F-06-readme-traceability-lists-nonexistent-sec-ids.md) | README names a SEC family the SRS lacks; 5.3 security untraced | Low | README claim; 5.3 | `README.md:214`; SRS §5.3 | Felix | Hien | Draft | Not sent |
