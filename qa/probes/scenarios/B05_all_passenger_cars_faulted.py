"""B-05 All four passenger cars faulted at once, then a Hall Call; one car recovered later.

Requirement: CC-02, SIM-05, EMG-02, EMG-03, EMG-04, 1.4 scope (ordinary service on P1-P4).
EXPECTED (written before running): P1-P4 idle at 5/10/15/20, G1 at 1. At t=1 every passenger
car gets MOTION_SERIOUS. EMG-02 / AC-013-1: each enters FAULT_HOLD and the operator sees a
FAULT alert per car. At t=5, 10/UP is pressed. SIM-05: the call is accepted and reported
PENDING; CC-02: the no-eligible-car condition is reported explicitly (an alert, the enum has
NO_ELIGIBLE_CAR) rather than a false assignment; G1 is a goods car and does not serve it
(1.4). At t=40 P2's fault is cleared and at t=41 a SUPERVISOR requests recovery (EMG-04):
P2 returns to AUTO and serves 10/UP with created_at still 5 (EMG-03). P1, P3, P4 stay held.

Run from the repo root:  python qa/probes/scenarios/B05_all_passenger_cars_faulted.py
"""

from _probe import call, car, events, expect, make, report, verdict

from contracts.config import PASSENGER_CARS
from contracts.enums import Direction, FaultKind, Role
from contracts.messages import (
    CabinInit,
    FaultCleared,
    FaultInjected,
    HallCallAck,
    HallCallPressed,
    RecoveryRequest,
    ServiceEvent,
)
from simulation.scenario import Scenario

floors = {"P1": 5, "P2": 10, "P3": 15, "P4": 20}
scenario = Scenario(
    name="B-05",
    description="P1-P4 MOTION_SERIOUS at t=1; 10/UP at t=5; P2 cleared + recovered at 40/41",
    fleet=tuple(CabinInit(car_id=c, floor=f) for c, f in floors.items())
    + (CabinInit(car_id="G1", floor=1),),
    inputs=tuple(FaultInjected(t_sim=1.0, car_id=c, kind=FaultKind.MOTION_SERIOUS)
                 for c in PASSENGER_CARS)
    + (
        HallCallPressed(t_sim=5.0, floor=10, direction=Direction.UP),
        FaultCleared(t_sim=40.0, car_id="P2", kind=FaultKind.MOTION_SERIOUS),
        RecoveryRequest(t_sim=41.0, car_id="P2", role=Role.SUPERVISOR),
    ),
    duration_s=120.0,
)

e = make("B-05", scenario)
e.advance_to(39.0)
mid = e.snapshot()
ack = events(e, HallCallAck)[0]
rid = ack.request_id
alert_tags = [a["kind"] + ":" + str(a["car_id"]) for a in mid["alerts"]]
print(f"-- at t=39: call {call(mid, rid)}; alerts {alert_tags}")
expect("every passenger car in FAULT_HOLD",
       all(car(mid, c)["mode"] == "FAULT_HOLD" for c in PASSENGER_CARS))
fault_alerts = {a["car_id"] for a in mid["alerts"] if a["kind"] == "FAULT"}
expect("a FAULT alert for each of P1-P4", fault_alerts == set(PASSENGER_CARS))
expect("10/UP accepted (SIM-05)", ack.accepted and rid is not None)
expect("10/UP PENDING with no owner while no car is eligible",
       call(mid, rid)["status"] == "PENDING" and call(mid, rid)["owner"] is None)
expect("no-eligible-car reported explicitly (an alert for the call)",
       any(a["kind"] == "NO_ELIGIBLE_CAR" for a in mid["alerts"]))
e.advance_to(e.end_t)
report("B-05", e)
end = e.snapshot()
served = events(e, ServiceEvent, event="HALL_CALL_SERVED")
expect("G1 never serves the ordinary call", all(s.car_id != "G1" for s in served))
expect("P2 recovered to AUTO", car(end, "P2")["mode"] == "AUTO")
expect("10/UP served by P2 after recovery", [(s.car_id, s.floor) for s in served] == [("P2", 10)])
expect("created_at kept at 5 (EMG-03)", call(end, rid)["created_at"] == 5.0)
expect("P1, P3, P4 still held",
       all(car(end, c)["mode"] == "FAULT_HOLD" for c in ("P1", "P3", "P4")))
verdict()
