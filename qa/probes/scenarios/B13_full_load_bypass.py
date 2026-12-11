"""B-13 A car at FULL_LOAD passes a same-direction Hall Call.

Requirement: CB-02, SEN-03 ("after reaching FULL_LOAD = 900 kg it shall not accept new
ordinary pickups"), 7.6 table "Overload at landing: exclude new pickup while full".
EXPECTED (written before running): P1 at floor 1 carries 12 passengers x 75 kg = 900 kg to
floor 30 (FULL). P2 idle at 1; P3, P4, G1 in MAINTENANCE. At t=2, 15/UP is pressed (ahead of
P1, same direction). P1 must not stop at 15; P2 serves 15/UP; P1 delivers all 12 at 30.

Run from the repo root:  python qa/probes/scenarios/B13_full_load_bypass.py
"""

from _probe import events, expect, run, verdict

from contracts.enums import CabinMode, Direction
from contracts.messages import CabinInit, HallCallPressed, Passenger, ServiceEvent
from simulation.scenario import Scenario

pax = tuple(Passenger(passenger_id=f"F-{i:02d}", weight_kg=75.0, destination=30) for i in range(12))
scenario = Scenario(
    name="B-13",
    description="P1 at 1 with 900 kg to 30, P2 idle at 1; 15/UP at t=2",
    fleet=(CabinInit(car_id="P1", floor=1, passengers=pax), CabinInit(car_id="P2", floor=1))
    + tuple(CabinInit(car_id=c, floor=1, mode=CabinMode.MAINTENANCE) for c in ("P3", "P4", "G1")),
    inputs=(HallCallPressed(t_sim=2.0, floor=15, direction=Direction.UP),),
    duration_s=150.0,
)

e = run("B-13", scenario)
p1_arr = [a.floor for a in events(e, ServiceEvent, car="P1", event="CAR_ARRIVED")]
expect("P1 does not stop at 15", 15 not in p1_arr)
served = events(e, ServiceEvent, event="HALL_CALL_SERVED")
expect("15/UP served by P2", [(s.car_id, s.floor) for s in served] == [("P2", 15)])
at30 = [d for d in events(e, ServiceEvent, event="DEST_SERVED") if d.floor == 30]
expect("all 12 delivered at 30", len(at30) == 12)
verdict()
