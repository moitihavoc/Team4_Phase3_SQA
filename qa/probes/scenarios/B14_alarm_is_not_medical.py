"""B-14 A passenger ALARM in a moving car is not turned into a MEDICAL mission.

Requirement: EMG-01, 7.6 table "Passenger ALARM: retain current ownership; raise alert".
EXPECTED (written before running): P1 at 1 carries a passenger to 30; the others idle at 1.
At t=10 (P1 moving) the passenger presses ALARM. EMG-01: an ALARM alert is raised for P1;
no MEDICAL alert and no mission is created; P1 keeps its route and delivers the passenger at
30 (ownership retained).

Run from the repo root:  python qa/probes/scenarios/B14_alarm_is_not_medical.py
"""

from _probe import events, expect, run, verdict

from contracts.config import CARS
from contracts.messages import AlarmPressed, CabinInit, Passenger, ServiceEvent
from simulation.scenario import Scenario

scenario = Scenario(
    name="B-14",
    description="P1 1->30 with a passenger; ALARM pressed in P1 at t=10",
    fleet=(CabinInit(car_id="P1", floor=1,
                     passengers=(Passenger(passenger_id="A", destination=30),)),)
    + tuple(CabinInit(car_id=c, floor=1) for c in CARS if c != "P1"),
    inputs=(AlarmPressed(t_sim=10.0, car_id="P1"),),
    duration_s=100.0,
)

e = run("B-14", scenario)
snap = e.snapshot()
kinds = [(a["kind"], a["car_id"]) for a in snap["alerts"]]
expect("ALARM alert for P1", ("ALARM", "P1") in kinds)
expect("no MEDICAL alert and no mission",
       not any(k == "MEDICAL" for k, _ in kinds) and not snap["missions"])
expect("P1 delivers the passenger at 30",
       [(d.car_id, d.floor) for d in events(e, ServiceEvent, event="DEST_SERVED")] == [("P1", 30)])
verdict()
