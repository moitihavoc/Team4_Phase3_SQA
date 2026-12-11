"""B-09 Door obstruction repeated ten times in a row, every time the door starts closing.

Requirement: DOOR-04, SAF-02, AC-009-1/2, SRS 7.5 sensor table ("Door obstruction: Re-open
and generate alert event"), DC-04 (protected ETA of other calls). The SRS gives no retry
limit, no nudging and no out-of-service rule for a door that keeps being obstructed.
EXPECTED (written before running): P1 at 27 picks up a passenger to 5 (t=0); P2 idle at 1;
P3, P4, G1 in MAINTENANCE. 20/DOWN is pressed at t=2. Each time P1's door enters CLOSING it is
obstructed, ten times. DOOR-04: every obstruction sends the door back to OPENING (ten
DOOR_REOPENED); AC-009-2: P1 never departs before the doors are closed and locked; 7.5: each
obstruction generates an alert event. After the last one P1 closes, leaves and delivers the
passenger. What should happen to 20/DOWN, which waits for P1 the whole time, is not stated
by the SRS (no retry limit): we record its wait and flag it for discussion.

Run from the repo root:  python qa/probes/scenarios/B09_obstruction_repeated.py
"""

from _probe import call, car, events, expect, make, report, verdict

from contracts.enums import CabinMode, Direction, FaultKind
from contracts.messages import CabinInit, FaultInjected, HallCallAck, HallCallPressed, ServiceEvent
from simulation.scenario import PassengerIntent, Scenario

scenario = Scenario(
    name="B-09",
    description="P1 at 27 (passenger to 5), 20/DOWN at 2; ten obstructions while closing",
    fleet=(CabinInit(car_id="P1", floor=27), CabinInit(car_id="P2", floor=1))
    + tuple(CabinInit(car_id=c, floor=1, mode=CabinMode.MAINTENANCE) for c in ("P3", "P4", "G1")),
    passengers=(PassengerIntent(t=0.0, passenger_id="PAX-0001", origin=27, destination=5),),
    inputs=(HallCallPressed(t_sim=2.0, floor=20, direction=Direction.DOWN),),
    duration_s=240.0,
)

e = make("B-09", scenario)
times = []
while len(times) < 10 and e.now < e.end_t:
    e.advance_to(round(e.now + 0.1, 3))
    if car(e.snapshot(), "P1")["door"] == "CLOSING":
        e.submit(FaultInjected(t_sim=0.0, car_id="P1", kind=FaultKind.OBSTRUCTION))
        times.append(e.now)
print("obstructions at:", ", ".join(f"{t:g}" for t in times))
e.advance_to(e.end_t)
report("B-09", e)
snap = e.snapshot()
reopened = events(e, ServiceEvent, car="P1", event="DOOR_REOPENED")
expect("ten obstructions, ten DOOR_REOPENED", len(times) == 10 and len(reopened) == 10)
dep = events(e, ServiceEvent, car="P1", event="CAR_DEPARTED")
expect("P1 did not depart before the last obstruction", all(d.t_sim > times[-1] for d in dep))
n_alerts = sum(1 for a in snap["alerts"] if a["kind"] == "OBSTRUCTION")
print(f"   OBSTRUCTION alerts in the snapshot: {n_alerts}")
expect("an alert event for the obstructions (7.5)", n_alerts >= 1)
expect("passenger delivered to 5",
       [(d.floor, d.passenger_id) for d in events(e, ServiceEvent, event="DEST_SERVED")]
       == [(5, "PAX-0001")])
rid = next(a.request_id for a in events(e, HallCallAck) if a.floor == 20)
srv = [s for s in events(e, ServiceEvent, event="HALL_CALL_SERVED") if s.ref_id == rid]
wait = srv[0].t_sim - 2.0 if srv else None
by = srv[0].car_id if srv else None
print(f"   20/DOWN served by {by} after {wait} s (owner {call(snap, rid)['owner']})")
expect("20/DOWN eventually served", bool(srv))
verdict()
