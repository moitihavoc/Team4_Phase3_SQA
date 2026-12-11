"""B-02 Hall Call at the floor where an idle car is standing.

Requirement: CB-04, DC-05, DOOR-02 (also AC-004-1).
EXPECTED (written before running): P1 stands idle at floor 20 with doors closed; a passenger
presses 20/UP at t=0 and wants floor 30. DC-05: the earliest feasible pickup is P1 with ETA 0,
so P1 serves the call where it stands: it opens its doors at floor 20 without travelling
(no CAR_DEPARTED before the pickup), HALL_CALL_SERVED at floor 20 within 1 s, the passenger
boards and is delivered to floor 30. No other car is sent.

Run from the repo root:  python qa/probes/scenarios/B02_call_at_car_floor.py
"""

from _probe import events, expect, run, verdict

from contracts.config import CARS
from contracts.messages import CabinInit, ServiceEvent
from simulation.scenario import PassengerIntent, Scenario

scenario = Scenario(
    name="B-02",
    description="P1 idle at 20, others at 1; 20/UP pressed at t=0, destination 30",
    fleet=(CabinInit(car_id="P1", floor=20),)
    + tuple(CabinInit(car_id=c, floor=1) for c in CARS if c != "P1"),
    passengers=(PassengerIntent(t=0.0, passenger_id="PAX-0001", origin=20, destination=30),),
    duration_s=80.0,
)

e = run("B-02", scenario)
served = events(e, ServiceEvent, event="HALL_CALL_SERVED")
departed = events(e, ServiceEvent, car="P1", event="CAR_DEPARTED")
expect("call served by P1 at floor 20", [(s.car_id, s.floor) for s in served] == [("P1", 20)])
expect("served within 1 s of the press", bool(served) and served[0].t_sim <= 1.0)
expect("P1 did not leave floor 20 before the pickup",
       bool(served) and all(d.t_sim >= served[0].t_sim for d in departed))
dest = events(e, ServiceEvent, event="DEST_SERVED")
expect("passenger delivered to 30", [(d.floor, d.passenger_id) for d in dest] == [(30, "PAX-0001")])
others = [m for m in events(e, ServiceEvent, event="CAR_DEPARTED") if m.car_id != "P1"]
expect("no other car moved", not others)
verdict()
