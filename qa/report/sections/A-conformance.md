# WS-A — Requirements conformance (Felix)

## Scope
All 89 requirement IDs of `docs/SRS-Group2-v1.1.pdf` (17 families; there is no SEC family), plus the un-numbered
security rules of 5.3, judged against Team 3's code at `b05f50b`. Second input: Team 3's `DECISIONS.md` (D-01…D-79),
checked for decisions that change observable behaviour against the SRS.

## Method
1. Read the SRS end to end before opening code; notes in [`qa/notes/srs-reading.md`](../../notes/srs-reading.md).
2. Extracted the 89 IDs from the PDF and indexed, per ID, the code that cites it and every test whose name carries it
   (all 89 are named, confirming Team 3's ID-level claim).
3. Wrote each row from the SRS sentence towards the code. For each row recorded how deep we checked
   (**Probe** / **Body** / **Name+code**) so the verdict never claims more than we looked at.
4. **A-3, high-risk rows** (SAF, DOOR, MOVE, EMG, SEN, CC-01, NFR-02/05): read the body of the test that names the ID
   and asked "could this fail if the behaviour were wrong?". Where the answer was no, wrote a probe in
   [`qa/probes/conformance/`](../../probes/conformance/) with the SRS expectation in its docstring *before* running it.
5. One mutation in a scratch worktree (SETUP §6) to settle DC-06: `AGE_LIMIT_S = 1e9` → suite still 671 passed.
6. **Tools.** Probes, the ID index, the matrix generator and the first drafts of the findings were produced with
   **Claude Code (Claude Opus 5.5)** under Felix's direction; every expected result is a verbatim SRS sentence, and Felix
   re-runs and reviews each finding before filing (Q-17).
7. **A-4:** every D-xx row against the SRS section it cites → [`qa/matrix/decisions-crosscheck.md`](../../matrix/decisions-crosscheck.md).

Baseline reproduced first: 671 passed / 1 skipped, ruff clean, AT-01 8.0 / 58.0 / 64.0 s (`qa/evidence/A-baseline.txt`).

## Results
Full table: [`qa/matrix/traceability.md`](../../matrix/traceability.md).

| Verdict | Rows | | Depth | Rows |
|---|---|---|---|---|
| Verified | 69 | | Probe | 12 |
| Partially verified | 18 | | Body | 23 |
| Not verified | 2 | | Name+code | 54 |
| Not implemented | 0 | | | |

Partially / not verified (20): CB-02, CC-01, CC-02, CC-04, DC-05, DC-06, DOOR-02, EMG-04, FRT-01, LOG-01, LOG-04,
NFR-03, NFR-06, SAF-02, SEN-02, SEN-03, SIM-03, UI-01, UI-02, UI-05. Each links a finding: ours below, or the other
streams' (F-20, F-40, F-41, F-42, F-45, F-60 … F-63), so the matrix doubles as the index of the whole report.

## Findings
| ID | Title | Severity | Requirement | Location | Derivation | Team 3 verdict |
|---|---|---|---|---|---|---|
| [F-01](../../findings/F-01-door-opens-with-invalid-door-zone-sensor.md) | Doors open on request while the position / door-zone sensor is faulted | High | DOOR-02, SAF-02, SEN-02 | `cabin/cabin.py:517-521`, `:324` | Claude Code (Claude Opus 5.5), SRS expectation | Not sent |
| [F-02](../../findings/F-02-wear-penalty-overrides-earliest-eta.md) | Wear penalty dispatches a car with a later pickup ETA | Medium | DC-05; D-78 | `dispatch/controller.py:484-493` | Claude Code (Claude Opus 5.5), SRS expectation | Not sent |
| [F-03](../../findings/F-03-maintenance-exit-skips-readiness-checks.md) | MAINTENANCE → AUTO without readiness checks | Medium | EMG-04, CC-04; D-09 | `cabin/cabin.py:741-742` | Claude Code (Claude Opus 5.5), SRS expectation | Not sent |
| [F-05](../../findings/F-05-requirement-named-in-test-but-not-verified.md) | "All 89 IDs covered": seven named tests cannot fail on their requirement | Medium | README claim | tests (see file); `README.md:53,214` | Claude Code (Claude Opus 5.5), SRS expectation | Not sent |
| [F-06](../../findings/F-06-readme-traceability-lists-nonexistent-sec-ids.md) | README names a SEC family that does not exist; 5.3 untraced | Low | README claim, 5.3 | `README.md:214`; SRS §5.3 | Claude Code (Claude Opus 5.5), SRS expectation | Not sent |

## What we could not test, and why
- 56 rows are judged from code and test names, not yet from every test body; they are marked *Name+code* in the matrix.
- UI rows (UI-01…05) are judged from the snapshot and `web/app.js`; the visual check is WS-C2 (Nhan).
- OPT / NFR-04…06 numbers and cross-version replay are WS-E (Giap); the matrix records only that the behaviour exists.
- The wear requirement is not in the SRS, so it has no row; its conflict with DC-05 is F-02, the 2 % / 5 % question is Giap's.

## Verdict on this area
Conformance is high: 69 of 89 requirements hold, the ACK/ownership, door-obstruction, fault-hold and medical-ETA logic
reproduce the SRS oracles exactly, and every ID is named by a test. It stops in three places: a sensor fault does not
stop a door from opening (F-01), a supervisor can return a car from maintenance with no readiness check (F-03), and
"authorized role" means a string the caller types (F-42, with WS-C1). Their own wear rule (D-78) quietly overrides DC-05 (F-02),
and for seven IDs the test that carries the name could not catch a violation (F-05; Cuong's F-60 and F-63 add DC-06 and the UI rows).

## Slide notes
- **Present F-01.** On screen: `python qa/probes/conformance/f01_door_opens_without_valid_door_zone.py` live; then the
  DOOR-02 sentence ("…and the door-zone sensor identifies the served landing") next to `cabin/cabin.py::_door`
  (checks `_at_landing()` and `hold`, never `_sensors_valid()`). Telemetry line `sensors_valid=False, door_zone=True`.
- Back-up: F-02 (a worn car loses a call to a slower car, 6 s → 8 s wait) and the matrix summary: 69 / 18 / 2 of 89.
- Q&A: why High not Critical for F-01 — the model's car really is at the landing; the missing part is the proof.
