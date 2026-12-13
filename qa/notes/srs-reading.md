# SRS-Group2-v1.1 — reading notes

Owner: Felix (everyone reads). What each section demands, in our own words, written while reading
`docs/SRS-Group2-v1.1.pdf` cover to cover and before opening any code.

Read 8 Dec 2026. 26 pages, version 1.1 (18 Oct 2026), authors: Team 2. **89 requirement IDs in 17 families**:
SYS 4, REQ 5, DC 6, CB 5, CC 4, MED 5, FRT 4, SAF 4, MOVE 6, DOOR 6, SEN 6, EMG 5, SIM 8, UI 5, LOG 4, OPT 6, NFR 6.
There is **no SEC family**; 5.3 security is prose. "Shall" = required. All times are simulation seconds.

## The model every number comes from
40 floors (1–40), passenger cars P1–P4, goods car G1. **2 s per floor, 6 s dwell per served stop.**
Constants: R = 3 floors, W = 5 s (grouping), DELAY_CAP = 10 s (cumulative, against a *fixed* reference ETA),
AGE_LIMIT = 60 s, MAX_LOAD = 1000 kg, FULL_LOAD = 900 kg, one-floor insertion cutoff (simulation-only).
Appendix B: all of these are "proposed baseline", still to be signed off — Team 3 may pick values the SRS leaves open,
but not change these without saying so.

## §1–3 Scope and interfaces
- In scope: hall calls, destinations after boarding, P1–P4 assignment, MEDICAL, Building-Staff freight, modeled
  doors/load/faults, monitoring, reproducible simulation, *offline* SATSA tuning. Out: paid priority, cameras,
  real motors, certified braking, hardware.
- 2.3 roles: Passenger, Medical Coordinator ("submit an **authenticated** medical transport mission"), Building
  Staff, Operator/Supervisor, Maintainer.
- 2.5 hard constraints: cabin safety interlocks, accepted onboard destinations, unique hall-call ownership; never
  guess a destination from UP/DOWN; never hold a call to build a group.
- 3.3/3.4 messages: HallCall, RouteProposal (command_id, expected_route_version), CabinTelemetry,
  MissionApproval, ServiceEvent. gRPC is a *target*; in-process is allowed. Every route command is idempotent by
  command_id; lost ACK → keep reservation, reconcile route version, never a second owner.

## §4 Features (normative IDs)
- **4.1 DC-01…06** ordinary service: validate floors / terminal directions, dedupe (floor, direction); eligibility
  uses position, direction, load, mode, freshness, stops, ETA; grouping only within R and W, no waiting; fixed-
  reference 10 s cumulative cap; earliest ETA then stable tie-break; ≥ 60 s calls evaluated first.
- **4.2 CB-01…05** cabin: accept a route only if version/position/doors/load/mode are valid, else reasoned NACK;
  move only locked, ≤ 1000 kg, no inhibiting fault; FULL bypasses new pickups; destinations committed; pickup and
  drop-off are separate events; overload → hold doors and motion, manual exit.
- **4.3 CC-01…04** control center: check role, floors, type; rejected grants change nothing; show fleet and
  "no eligible car" explicitly; supervisor step before a faulted car returns.
- **4.4 MED-01…05**: fleet-wide lowest *ETA after onboard drop-offs* (eq. 5), car-ID tie-break, ACK-confirmed;
  unpicked calls returned with original timestamps; UNAVAILABLE + alert, re-evaluated; direct leg after boarding.
- **4.5 FRT-01…04**: **authenticate staff**, validate declaration/floors/payload/capability; drain passengers,
  verified empty handoff; direct leg; release on unloading, held/failed otherwise. G1 preferred.
- **4.6 SAF-01…04**: never move with unlocked doors, invalid position, overload or inhibiting fault; never open
  moving or outside a valid landing door zone, reopen on obstruction; serious fault between floors → stop, lock,
  alert, reassign only after reconciliation; one owner per call.
- 4.7 equations (1)–(5) and pseudocode; 4.8 **OPT-01…06** offline SATSA over R ∈ 1..5, W ∈ 0..10, fitness
  J = mean + λ·P95 + μ·unserved fraction, unsafe candidates rejected (never penalised), compare against (3,5) and
  full grid on held-out traces, activation only by Control Center at a safe boundary.
- 4.9 worked examples = the oracles of AT-01…AT-04 (8 / 58 / 64 s; 14 s; P2 at 20 s; 58 / 64 / 122 s).

## §5 Non-functional
- **NFR-01…06** (table 5.1): immediate acknowledgement, cap preserved, AGE_LIMIT protection + wait metrics,
  dispatch wall time + unserved + fault-reassigned, deterministic replay, SATSA run records. They are "proposed
  engineering acceptance targets", so a measurement, not a number, is required.
- 5.2 cabin veto beats ordinary, MEDICAL and FREIGHT. 5.3 **only authorized medical and building roles submit
  missions; supervisor approves return from maintenance/fault; CC logs approvals, refusals, alerts, route-version
  decisions** (no IDs). 5.4 separate modules, deterministic injection, idempotent commands. 5.5 priority order.

## §6 Feasibility
Design-stage SRS: nothing was built or benchmarked by Team 2. AT-01…AT-06 table (6.4) is the acceptance oracle.
The reference script `Smart_Elevator_Dispatch_Feasibility_Demo.py` is not shipped (Team 3 D-41).

## §7 Models (normative IDs)
- **7.1 SYS-01…04** + authority table (Dispatch owns calls, Cabin owns route and is the only ACKer, CC grants
  missions with a *valid, recorded role authorization*, engine owns order).
- **7.2 REQ-01…05** records and lifecycle (provisional reservation, confirmed only after ACK).
- **7.3 MOVE-01…06** continuous position, move only when accepted+locked+valid, no teleport, same-direction
  insertion, no reversal while committed, one-floor cutoff.
- **7.4 DOOR-01…06** five door states; open only stationary **and the door-zone sensor identifies the landing**;
  configurable dwell; obstruction while closing → OPENING; no open while moving / between floors / locked fault;
  destination only after boarding.
- **7.5 SEN-01…06** timestamped readings; invalid readings never count as safe; load limits; manual exit; empty
  handoff needs count 0 + exit events + consistent load; conflicts → DRAINING / HOLD_PENDING_REVIEW.
- **7.6 EMG-01…05** ALARM ≠ MEDICAL ≠ FIRE ≠ FAULT_HOLD; FAULT_HOLD keeps doors locked; reassigned calls keep their
  age; supervisor returns from FAULT_HOLD **or MAINTENANCE** only after readiness checks; unserved MEDICAL never
  silently dropped.
- **7.7 SIM-01…08** RUNNING/PAUSED/STOPPED, pause freezes everything, reset + replay, (time, priority, seq)
  order, PENDING when no car fits, command_id idempotency, no second owner before reconciliation, adapters publish
  feedback only.
- **7.8 UI-01…05** fleet view, hall pending vs assigned, destination pending vs served, explicit UNAVAILABLE,
  console with state/time/ownership/route versions.
- **7.9 LOG-01…04** log the listed events; trace + config reproduces decisions; wait/unserved/violation/medical/
  freight metrics; SATSA runs separate.

## §8–9, appendices
Backlog US-001…016 with Given/When/Then; 9.1 maps 26 checks (TC-…), 9.2 gives oracles, 9.3 edge cases (useful for
Hien), App. B open decisions (incl. "select app authentication mechanism"), App. D contracts (repeated command_id
with a different payload is an error).

## Things the SRS does not contain (so do not cite an ID for them)
- **Wear leveling** (2 % monthly, 5 % in 6 months): Steve's e-mail, reproduced in Team 3's DECISIONS.md D-71…D-79.
- **Security IDs**: none; cite 2.3, 5.3, 7.1 and FRT-01 / CC-01.
- A door-obstruction retry limit, an ACK timeout value, a telemetry staleness value: open, filled by D-xx.
