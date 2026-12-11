"""B-06 Serious fault on the car that is on its way to a committed pickup.

Requirement: SAF-03, EMG-02, EMG-03, DOOR-05 (also AC-010-1/2).
EXPECTED (written before running): AT-01 fleet: P1 idle at 31, P2-P4 and G1 at 1. 27/DOWN
(destination 5) at t=0, P1 is assigned and leaves. At t=3 (P1 between 30 and 29) P1 gets
MOTION_SERIOUS. SAF-03 / EMG-02: P1 stops, enters FAULT_HOLD, keeps its doors closed and
locked (never opens while held), a FAULT alert reaches the operator. EMG-03 / SAF-03: the
unpicked call is reassigned to another eligible car after reconciliation, keeping
created_at = 0, and P1 is not reconsidered. The passenger is picked up at 27 and delivered
at 5 by the other car.

Run from the repo root:  python qa/probes/scenarios/B06_fault_during_pickup.py
"""

from _probe import call, car, events, expect, run, verdict

from contracts.config import CARS
from contracts.enums import FaultKind
from contracts.messages import CabinInit, FaultInjected, ServiceEvent
from simulation.scenario import PassengerIntent, Scenario

scenario = Scenario(
    name="B-06",
    description="AT-01 with MOTION_SERIOUS on P1 at t=3, on its way to 27/DOWN",
    fleet=(CabinInit(car_id="P1", floor=31),)
    + tuple(CabinInit(car_id=c, floor=1) for c in CARS if c != "P1"),
    passengers=(PassengerIntent(t=0.0, passenger_id="PAX-0001", origin=27, destination=5),),
    inputs=(FaultInjected(t_sim=3.0, car_id="P1", kind=FaultKind.MOTION_SERIOUS),),
    duration_s=200.0,
)

e = run("B-06", scenario)
snap = e.snapshot()
p1 = car(snap, "P1")
expect("P1 in FAULT_HOLD with doors closed", p1["mode"] == "FAULT_HOLD" and p1["door"] == "CLOSED")
expect("P1 never opened its doors after the fault",
       not [m for m in events(e, ServiceEvent, car="P1")
            if m.t_sim >= 3 and m.event == "DOOR_OPENING"])
expect("FAULT alert for P1",
       any(a["kind"] == "FAULT" and a["car_id"] == "P1" for a in snap["alerts"]))
served = events(e, ServiceEvent, event="HALL_CALL_SERVED")
expect("call reassigned and served by another car",
       len(served) == 1 and served[0].car_id != "P1" and served[0].floor == 27)
c = call(snap, "HC-0001")
expect("created_at kept at 0 (EMG-03)", c is not None and c["created_at"] == 0.0)
dest = events(e, ServiceEvent, event="DEST_SERVED")
expect("passenger delivered to 5", [(d.floor, d.passenger_id) for d in dest] == [(5, "PAX-0001")])
verdict()
