# WS-B — Scenario and edge-case testing (Hien)

## Scope
WS-B covers end-to-end behaviour of the simulator. It runs whole scenarios through Team 3's real
Engine with the real Dispatch, Cabin and Control Center modules. It has two parts:

- **B-1:** reproduce Team 3's published acceptance results (README table, SRS 6.4 / 9.2
  oracles) for AT-01 to AT-05 and DEMO.
- **B-2:** 15 new edge-case scenarios that Team 3's acceptance set does not cover.

Expected results are checked against these parts of the SRS (Team 2, v1.1):
- SYS-03, REQ-01/02, DC-01/04/05/06 and CC-02
- CB-02/04/05, MOVE-05, DOOR-02/04, SEN-03 and SAF-01..04
- EMG-01..04 and MED-01/02/04
- SIM-03/04/05
- the 7.3 / 7.5 / 7.6 tables
- AC-002-2, AC-003-2/3, AC-010-1/2 and AC-011-2

## Method
1. **B-1, reproduction:** run the following command and compare its output line by line with
   the README acceptance table.

   ```bash
   python -m app.headless --scenario <AT-01 | AT-02 | AT-03 | AT-04 | AT-05-ack-lost | AT-05-unsafe | DEMO>
   ```

   Output is in [`qa/evidence/B-AT/`](../../evidence/B-AT/). The test cases are Team 3's own
   scenarios, and the comparison was done by hand.
2. **B-2, new scenarios:** there is one probe per scenario in
   [`qa/probes/scenarios/`](../../probes/scenarios/), `B01_*.py` to `B15_*.py`. They share the
   helper [`_probe.py`](../../probes/scenarios/_probe.py). Each probe:
   - builds a `Scenario` (fleet, passengers, timed inputs);
   - steps the Engine in simulated time;
   - prints the event timeline;
   - runs `CHECK ok / DEVIATION` assertions;
   - writes its event log to `qa/evidence/B-XX-log.jsonl`.

   No server and no wall clock are involved, so every run is deterministic. Re-runs gave the
   same log sha256.
3. **Expected results first:** each probe's docstring states the EXPECTED behaviour, with the SRS
   sentence it comes from.
   - B-01's expectation was committed with its evidence (`1491ef0`).
   - B-02 to B-15 were committed in `a2476e9` before any of them was run.
4. **Gen AI use:**
   - **Manual:** the 15 scenario ideas come from the WS-B plan in
     [`phase3_plan.md`](../../phase3_plan.md).
   - **Claude Code (Claude Opus 5.5)**, in a session driven by Hien, generated:
     - the concrete inputs and the expected results, from the cited SRS sentences;
     - the probe code;
     - the finding write-ups;
     - the rows in the team's testing log.
   - Hien reviews all of it against the SRS.
5. **Locating deviations:** each deviation was traced to `file:line` in Team 3's code. Both
   findings have a one-command reproduction, and their output is saved in `qa/evidence/`.

Run any probe from the repository root, for example:

```bash
python qa/probes/scenarios/B05_all_passenger_cars_faulted.py
```

## Results
**B-1:** all seven runs match the README.

| Scenario | Published result | Reproduced result |
|---|---|---|
| AT-01 | Times 8 / 58 / 64 s | Matches |
| AT-02 | Floor 29 picked up at 4 s, floor 27 at 14 s | Matches |
| AT-03 | ETAs P1 = 90, P2 = 20, P4 = 58; P2 chosen; P3 and G1 excluded | Matches |
| AT-04 | Times 44 / 50 / 60 (LOADED) / 64 / 122 s | Matches |
| AT-05, both variants | Never two owners | Matches |
| DEMO | Runs to 3600 s with 0 unserved | Matches |

The AT-01 log sha256 is `c9785864…f979`.

**B-2:** 15 scenarios. B-01's timeline was checked by hand against its docstring. B-02 to B-15
run 69 automatic checks: 67 behaved as expected and 2 deviated. Output for each is in
`qa/evidence/BXX-output.txt`.

| # | Scenario | Requirement | Checks | Result |
|---|---|---|---|---|
| B-01 | Floors 0, 41 and −1; terminal calls 1/DOWN and 40/UP | SYS-03, AC-003-3 | by hand | As expected: rejected with a reason; 1/UP and 40/DOWN served |
| B-02 | Hall Call at the floor where an idle car stands | CB-04, DC-05, DOOR-02 | 5/5 | Served at t = 0 without moving |
| B-03 | Same call pressed again while active, while the doors are open, and later | REQ-02, DC-01, AC-003-2 | 7/7 | Duplicates keep the id and `created_at`; later presses get a new id |
| B-04 | Calls in the opposite direction, ahead of and behind the moving car | MOVE-05, CB-04, 7.3 | 4/4 | No reversal before 30; 15/DOWN, then 5/DOWN |
| B-05 | All four passenger cars faulted, then a Hall Call | CC-02, SIM-05, EMG-02..04 | 9/10 | **No no-eligible-car report → F-20** |
| B-06 | Serious fault on the car heading to a committed pickup | SAF-03, EMG-02/03, AC-010 | 6/6 | Doors stay locked; call reassigned with `created_at` kept |
| B-07 | MEDICAL mission when only G1 is in service | MED-01/04, AC-011-2 | 7/7 | G1 excluded; UNAVAILABLE with an alert; reserved on P2 when it returns |
| B-08 | Overload exactly when the doors start to close (T − 1 ms, T, T + 0.5 s) | SEN-03, CB-02/05, SAF-01 | 5/5 | The car never moves above 1000 kg |
| B-09 | Door obstructed 10 times in a row | DOOR-04, SAF-02, 7.5 | 4/5 | **Call held 68 s while P2 idle; no SRS limit → F-21.** Missing alert already filed by WS-D |
| B-10 | Reset mid-run, to the same and to another scenario | SIM-03, AC-002-2 | 3/3 | sha256 equals a fresh run; nothing leaks |
| B-11 | Two MEDICAL missions submitted in the same instant | SAF-04, MED-02/04 | 5/5 | One reserved, the other UNAVAILABLE then queued, never two on one car |
| B-12 | New calls while all four cars are moving | SIM-05, REQ-01 | 3/3 | Assigned at once as same-direction insertions |
| B-13 | Car at FULL_LOAD passes a same-direction call | CB-02, SEN-03, 7.6 | 3/3 | P1 bypasses floor 15; P2 serves it |
| B-14 | Passenger ALARM in a moving car | EMG-01, 7.6 | 3/3 | ALARM alert only; no MEDICAL mission |
| B-15 | Calls at the car's own floor while its doors are closing | CB-04, DOOR-04 | 3/3 | Reopens for the same direction; the other direction goes to P2 |

Each scenario also has a row in the team's Testing Collaboration Log (Google Doc). Each row gives
the input, the derivation, the expected and actual output, `file:line` and a conclusion.

## Findings
| ID | Title | Severity | Requirement | Location | Derivation | Team 3 verdict |
|---|---|---|---|---|---|---|
| [F-20](../../findings/F-20-no-eligible-car-not-reported.md) | All passenger cars out of service: a Hall Call waits PENDING with no no-eligible-car report | Medium | CC-02, SIM-05 | `dispatch/controller.py:467`; `contracts/enums.py:172` | Claude Code (Claude Opus 5.5); scenario chosen by hand | Not sent |
| [F-21](../../findings/F-21-repeated-obstruction-no-limit.md) | Repeated obstruction holds the car and its owned call indefinitely; the SRS has no retry or reassignment rule | Low (SRS gap) | DOOR-04, 7.5, DC-06 | SRS §7.4–7.5; `cabin/cabin.py:716-720`; `dispatch/controller.py:429-432` | Claude Code (Claude Opus 5.5); scenario chosen by hand | Not sent (Needs discussion) |

Full write-ups are in `qa/findings/`. Evidence is in `qa/evidence/F-20-no-eligible-car.txt`,
`F-21-repeated-obstruction.txt`, `B-05-log.jsonl` and `B-09-log.jsonl`.

## What we could not test, and why
- **The UI:** every scenario runs headless against the Engine. The F-20 claim that the hall
  view shows only an outlined arrow comes from reading `web/app.js:249-252`, not from a
  screenshot. The UI belongs to WS-C2.
- **Real time:** simulated time is stepped by the probe. Timing on a running server at
  `--speed` other than 1 was not measured.
- **Mission fault during LOADED transit:** B-06 covers a passenger pickup only. A serious fault
  on G1 while it carries cargo was not run.
- **Exhaustive search:** the 15 scenarios are hand-picked edge cases, not a systematic or
  random search. Combinations of more than two simultaneous events were not explored.

## Verdict on this area
- **What works:** the acceptance results reproduce exactly and deterministically. The core
  dispatch and safety logic holds at the edges we tried:
  - duplicates and terminal floors;
  - overload at the exact instant the doors start to close;
  - fault reassignment that keeps the original `created_at`;
  - MEDICAL missions that conflict or have no eligible car;
  - reset mid-run.
- **Where it stops:** reporting when the fleet cannot serve. A Hall Call with no eligible car
  waits silently (F-20). A car whose door is obstructed again and again keeps its call
  indefinitely, because the SRS gives no rule for either case (F-21).

## Slide notes
- **F-20:** at t = 39 s the snapshot shows 10/UP as PENDING with no owner, and the only alerts
  are four FAULT alerts. Put next to it B-07, where a MEDICAL mission in the same situation gets
  "No eligible car for MS-0001". Run live:

  ```bash
  python qa/probes/scenarios/B05_all_passenger_cars_faulted.py
  ```

- **B-08**, a passed edge case worth showing: the three-row timing table (4.999 s / 5.000 s /
  5.5 s). The car holds in OVERLOAD_HOLD or leaves with 975 kg, and never moves overloaded.
