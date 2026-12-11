"""B-15 Hall Calls pressed at a car's own floor while its doors are closing.

Requirement: CB-04 (correct-direction pickup), SIM-05, REQ-01; DOOR-04 / D-51 for reopening.
EXPECTED (written before running): P1 at 20 picks up passenger A (20->30) at t=0; P2 idle at 1;
P3, P4, G1 in MAINTENANCE. While P1's doors are CLOSING (found by stepping the run), 20/UP and
20/DOWN are pressed. Both are accepted and both are served in the end; the SRS does not say
whether P1 must reopen for the late 20/UP. CB-04: P1 is going UP, so it must not complete
20/DOWN at floor 20 now; 20/DOWN is served by a car going DOWN (P2, or P1 after it reaches 30).

Run from the repo root:  python qa/probes/scenarios/B15_press_while_closing.py
"""

from _probe import call, car, events, expect, make, report, verdict

from contracts.enums import CabinMode, Direction
from contracts.messages import CabinInit, HallCallAck, HallCallPressed, ServiceEvent
from simulation.scenario import PassengerIntent, Scenario

scenario = Scenario(
    name="B-15",
    description="P1 at 20 takes A to 30; 20/UP and 20/DOWN pressed while P1 is closing",
    fleet=(CabinInit(car_id="P1", floor=20), CabinInit(car_id="P2", floor=1))
    + tuple(CabinInit(car_id=c, floor=1, mode=CabinMode.MAINTENANCE) for c in ("P3", "P4", "G1")),
    passengers=(PassengerIntent(t=0.0, passenger_id="A", origin=20, destination=30),),
    duration_s=150.0,
)

e = make("B-15", scenario)
while e.now < 20 and car(e.snapshot(), "P1")["door"] != "CLOSING":
    e.advance_to(round(e.now + 0.1, 3))
t_press = e.now
print(f"P1 closing at t={t_press:g}: pressing 20/UP and 20/DOWN")
e.submit(HallCallPressed(t_sim=0.0, floor=20, direction=Direction.UP))
e.submit(HallCallPressed(t_sim=0.0, floor=20, direction=Direction.DOWN))
e.advance_to(e.end_t)
report("B-15", e)
snap = e.snapshot()
acks = {a.direction: a for a in events(e, HallCallAck) if a.t_sim == t_press}
expect("both presses accepted", len(acks) == 2 and all(a.accepted for a in acks.values()))
expect("both calls served",
       all(call(snap, a.request_id)["status"] == "SERVED" for a in acks.values()))
dn = acks.get("DOWN")
srv = [s for s in events(e, ServiceEvent, event="HALL_CALL_SERVED")
       if dn and s.ref_id == dn.request_id]
a30 = [d.t_sim for d in events(e, ServiceEvent, event="DEST_SERVED") if d.passenger_id == "A"]
by, at = (srv[0].car_id, srv[0].t_sim) if srv else (None, None)
print(f"   20/DOWN served by {by} at {at}; A at 30 at {a30}")
expect("20/DOWN not completed by P1 on its way up",
       bool(srv) and not (srv[0].car_id == "P1" and a30 and srv[0].t_sim < a30[0]))
verdict()
