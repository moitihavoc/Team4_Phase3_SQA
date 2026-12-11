"""B-04 Calls in a direction the moving car cannot serve now (behind it and ahead of it).

Requirement: MOVE-05, CB-04, 7.3 table "Opposite-direction call while moving".
EXPECTED (written before running): only P1 is in service (P2-P4, G1 in MAINTENANCE). A
passenger rides P1 from 1 to 30 (pressed at t=0). At t=20, while P1 travels UP near floor 8,
15/DOWN (ahead, wrong direction) and 5/DOWN (behind) are pressed. 7.3: "leave it pending or
allocate another eligible car; no instant reversal". CB-04: a Hall Call completes only on a
correct-direction pickup. So P1 does not stop for 15/DOWN on the way up, does not reverse
before delivering at 30, then serves 15/DOWN and afterwards 5/DOWN on the way down.

Run from the repo root:  python qa/probes/scenarios/B04_opposite_direction_call.py
"""

from _probe import events, expect, run, verdict

from contracts.config import CARS
from contracts.enums import CabinMode, Direction
from contracts.messages import CabinInit, HallCallPressed, ServiceEvent
from simulation.scenario import PassengerIntent, Scenario

scenario = Scenario(
    name="B-04",
    description="P1 only; 1->30 at t=0; 15/DOWN and 5/DOWN pressed at t=20 while P1 goes up",
    fleet=(CabinInit(car_id="P1", floor=1),)
    + tuple(CabinInit(car_id=c, floor=1, mode=CabinMode.MAINTENANCE) for c in CARS if c != "P1"),
    passengers=(PassengerIntent(t=0.0, passenger_id="PAX-0001", origin=1, destination=30),),
    inputs=(
        HallCallPressed(t_sim=20.0, floor=15, direction=Direction.DOWN),
        HallCallPressed(t_sim=20.0, floor=5, direction=Direction.DOWN),
    ),
    duration_s=200.0,
)

e = run("B-04", scenario)
dest30 = [d.t_sim for d in events(e, ServiceEvent, event="DEST_SERVED") if d.floor == 30]
served = {s.floor: s.t_sim for s in events(e, ServiceEvent, event="HALL_CALL_SERVED")}
arrivals = [(a.t_sim, a.floor) for a in events(e, ServiceEvent, car="P1", event="CAR_ARRIVED")]
expect("passenger delivered at 30", bool(dest30))
expect("no stop at 15 on the way up",
       bool(dest30) and not any(f == 15 and t < dest30[0] for t, f in arrivals))
expect("15/DOWN served after the delivery at 30", bool(dest30) and served.get(15, -1) > dest30[0])
expect("5/DOWN served after 15/DOWN", served.get(5, -1) > served.get(15, 1e9))
verdict()
