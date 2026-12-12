# F-01 — Doors open on request while the position / door-zone sensor is faulted

| Field | Value |
|---|---|
| Requirement | DOOR-02, SAF-02, SEN-02 (and the 7.5 sensor table: invalid position/door-zone → "hold the cabin") |
| Location | `cabin/cabin.py:517-521` (`Cabin._door`: opens if `_at_landing()` and not FAULT_HOLD; `_sensors_valid()` never checked) and `cabin/cabin.py:324` (`door_zone` computed from internal position, ignoring sensor faults) |
| Severity | **High** — a Critical-section safety requirement (4.6, 7.4) is not met at the sensor-fault edge. Not Critical: in the model the car really is at a landing, so no simulated passenger is exposed; the guard that should prove it is missing. |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing (_Felix, date_). |
| Team 3 verdict | Not sent yet (Team 3 reviews via the shared log) |

## Summary
When the position or door-zone sensor is faulted (POSITION_SENSOR or SENSOR_CONFLICT), a passenger's door-open request still opens the doors, and the cabin's telemetry keeps reporting a valid door zone. The SRS makes a valid door-zone reading a precondition for opening and forbids treating an invalid reading as safe.

## Steps
```bash
python qa/probes/conformance/f01_door_opens_without_valid_door_zone.py
```

## Input
Fleet: P1 idle at floor 10, doors closed. t=1.0 s: `FaultInjected(P1, POSITION_SENSOR)` (run 2: `SENSOR_CONFLICT`). t=2.0 s: `DoorRequest(P1, open=True)`. Run to t=20 s.

## Expected
> DOOR-02: "The Cabin shall open simulated doors at an approved stop only when it is stationary **and the door-zone sensor identifies the served landing**."
> SAF-02: "Do not open doors while moving or outside a valid landing door zone."
> SEN-02: "A reading identified as missing, stale or mutually inconsistent shall not be treated as proof …"; 7.5: "Invalid readings must block or defer an operation. They must never be silently turned into a safe value."

So with the position/door-zone reading invalid, the open request is refused (or deferred) and telemetry does not claim a valid door zone.

## Actual
Both runs: `DOOR_OPENING` 2.0 → `DOOR_OPENED` 3.0 → `DOOR_CLOSING` 7.0 → `DOOR_CLOSED_LOCKED` 8.0, while every telemetry sample reports `sensors_valid=False` **and** `door_zone=True`.

Cause (code reading): `cabin/cabin.py::_door` only checks `_at_landing()` (the model's internal position) and `hold != FAULT_HOLD`; `_sensors_valid()` is used for motion (`_can_move`) but never for door opening. Their interlock helper (`tests/contract/helpers.py::assert_door_interlocks`) checks the cabin's own `door_zone` flag, which stays True, and is only run on AT-01 without faults, so the suite cannot see this.

## Evidence
- `qa/evidence/F-01-probe-output.txt`

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:
