# F-63 — README says all 89 requirement IDs are covered, but the UI code is never executed and the UI-02 test checks something else

| Field | Value |
|---|---|
| Requirement | README "Project at a glance" ("All 89 SRS requirement IDs covered"); UI-02 ("The hall-panel display shall distinguish an accepted pending call from an assigned call and shall remove its active indicator only after verified service") |
| Location | Tests: `tests/control_center/test_api.py:389`, `tests/engine/test_requirements.py:153`, `:170`; code not exercised: `web/app.js:402`–`:413` (`renderHall`) |
| Severity | **Medium** — rubric: a README claim not supported. Every ID is *named* by a test (README "Requirement traceability" says exactly that, and it is true), but for UI-02 the named test does not check the requirement. |
| Environment | commit `b05f50b` (checkout HEAD `065ebf7`, nothing outside `qa/` changed), Python 3.12.6, Windows 11 |
| Workstream / owner | WS-D / Cuong |
| Checked by | _Nhan — pending_ |
| Derivation | Mutations and this write-up generated with Claude Code (Claude Opus 5.5) in a session driven by Cuong. Expected result taken from the cited SRS / DECISIONS sentence before the run; **review by Cuong pending** |
| Team 3 verdict | Not sent yet |

_Related: Nhan (WS-C2) tests the UI by hand. This finding is about the test suite, not about how the UI looks._

## Summary
No test runs the JavaScript in `web/`. Two tests search `app.js` for fixed pieces of text. The only test carrying the ID UI-02 checks that an impossible hall call is refused by the API, which is D-18, not the hall-panel indicators. The indicators can be broken in both ways UI-02 forbids and the suite stays green.

## Steps
```bash
python qa/probes/mutation/run_mutations.py T03 T04   # about 4 minutes
grep -rn "UI_02" tests/                              # the only test with that ID
```

## Input
Mutations T03 and T04 of `renderHall` in `web/app.js`, one at a time, full suite.

## Expected
> UI-02: distinguish pending from assigned; remove the active indicator only after verified service.

The test named after UI-02 fails when either half is broken.

## Actual
| Mutation | Change | Suite |
|---|---|---|
| T03 | a pending call is drawn exactly like an assigned one | 671 passed |
| T04 | the light goes out when the call is *assigned*, before service | 671 passed |

**Observation for WS-C2 (not part of this finding):** `web/app.js:251` and `:406` draw `RESERVED` like `ASSIGNED`. `contracts/enums.py:48` defines RESERVED as "provisional owner, waiting for Cabin ACK (REQ-03)", so a call looks assigned before the car has confirmed it. We read this in the code and did not look at it on screen.

## Evidence
- `qa/evidence/D1-mutation-T03.txt`, `-T04.txt`

## Team 3 review
- Sent: _not yet_ (send once *Checked*; Felix coordinates the channel)
- Their verdict: _pending — due Thu 10 Dec 18:00_
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:
