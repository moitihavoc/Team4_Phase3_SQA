# F-05 — "All 89 SRS IDs covered": for seven IDs the named test cannot fail on the requirement

| Field | Value |
|---|---|
| Requirement | Claim: README "tests/ ← All 89 SRS requirement IDs covered" and "each of the 89 requirement IDs … is named by at least one test function". IDs: DC-05, DOOR-02, SAF-02, EMG-04, CC-04, CC-02, LOG-01. DC-06 / NFR-03 are filed by Cuong as F-60, the UI rows as F-63; not repeated here |
| Location | Tests: `tests/contract/test_dispatch.py:233` (DC-05); `tests/contract/helpers.py:200` (`assert_door_interlocks`, DOOR-02/SAF-02); `tests/contract/test_cabin.py:519` and `tests/control_center/test_control_center_unit.py` `test_EMG_04_recovery_from_maintenance_is_approved` (EMG-04/CC-04); `tests/cabin/test_system_missions_ops.py` `test_SY_27_CC_02_…` (CC-02); `tests/engine/test_engine.py` `test_LOG_01_…` (LOG-01). Claim: `README.md:53`, `README.md:214` |
| Severity | **Medium** — a README claim not supported by the code (rubric). The ID-level claim holds (0 IDs missing); the *verification* claim does not. |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix (DC-06 and UI cases moved to Cuong's F-60 / F-63) |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing; the per-test analysis (which test cannot fail, and why) was done by Claude reading the test bodies and checked by Felix (_Felix, date_). |
| Team 3 verdict | Not sent yet (Team 3 reviews via the shared log) |

## Summary
Team 3 claims all 89 SRS IDs are covered because each ID appears in a test name. For seven IDs the test carrying the name cannot fail when the requirement is violated: it tests something else or encodes the deviation. Three of our own findings (F-01, F-02, F-03) violate requirements whose named tests stay green.

## Steps
```bash
# behaviour that breaks the requirement while the named test stays green:
python qa/probes/conformance/f02_wear_penalty_overrides_earliest_eta.py && pytest -q tests/contract/test_dispatch.py -k DC_05
```
(same pattern: F-01 probe + `-k DOOR_02`, F-03 probe + `-k EMG_04`)

## Input
The inputs of F-01, F-02 and F-03, run next to the test that names the violated requirement; for CC-02 and LOG-01, the test bodies themselves.

## Expected
A test that names a requirement fails when that requirement's behaviour is wrong.

## Actual
| ID | Test that names it | Why it cannot catch a violation |
|---|---|---|
| DC-05 | `test_DC_05_equal_eta_ties_break_by_car_id` | Equal ETAs, zero trip counters; the wear penalty that breaks DC-05 (F-02) is never exercised. |
| DOOR-02, SAF-02 | `test_SAF_01_SAF_02_MOVE_02_DOOR_02_door_interlocks` | One AT-01 run without faults; the helper trusts the cabin's own `door_zone` flag (F-01). |
| EMG-04, CC-04 | `test_EMG_04_maintenance_refuses_routes_until_recovery`, `test_EMG_04_recovery_from_maintenance_is_approved` | Assert AUTO / approval after RecoveryApproved alone, with no readiness check (F-03). |
| CC-02 | `test_SY_27_CC_02_…`, `test_CC_02_…` (2) | Check alert acknowledgement and mission-status immutability, not the fleet display (mode, position, door, faults). |
| LOG-01 | `test_LOG_01_jsonl_file_has_every_entry` | Compares file length with the in-memory log; no listed event kind is checked. |

The behaviour behind CC-02 and LOG-01 is present (snapshot fields, `web/app.js`, bus log); only the verification is missing.

## Evidence
- `qa/evidence/F-01-probe-output.txt`, `F-02-probe-output.txt`, `F-03-probe-output.txt`
- Related: [F-60](F-60-age-limit-has-no-effect.md) (DC-06, Cuong), [F-63](F-63-ui-requirements-untested.md) (UI, Cuong), [F-65](F-65-rules-without-a-test.md) (guards without a test, Cuong)
- `qa/matrix/traceability.md` (Depth column)

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
