"""F-02 probe: the D-78 wear penalty dispatches a car with a later pickup ETA.

Expected (SRS DC-05, AC-005-2): "Prefer earliest feasible pickup ETA; use stable
tie-breaking"; "the earliest feasible pickup ETA wins subject to the defined tie break".

Setup: P1 idle at 12, P2 idle at 5, hall call 9 UP. P1's ETA is 6 s, P2's 8 s.
Run A: both trip counters 0. Run B: P1 has travelled 1000 floors more than P2.

Run from the repo root:  python qa/probes/conformance/f02_wear_penalty_overrides_earliest_eta.py
"""

from _common import events, run

from contracts.enums import Direction
from contracts.messages import CabinInit, HallCallPressed
from simulation.scenario import Scenario

for label, p1_trip in (("A (equal wear)", 0.0), ("B (P1 more worn)", 1000.0)):
    scenario = Scenario(
        name="F02",
        fleet=(
            CabinInit(car_id="P1", floor=12, trip_floors=p1_trip),
            CabinInit(car_id="P2", floor=5),
        ),
        duration_s=40.0,
        inputs=(HallCallPressed(t_sim=1.0, floor=9, direction=Direction.UP),),
    )
    engine = run(scenario)
    served = [
        (e["t_sim"], e["car_id"])
        for e in events(engine, "ServiceEvent")
        if e.get("event") == "HALL_CALL_SERVED"
    ]
    t, car = served[0]
    print(f"Run {label}: 9 UP served by {car} at t={t:.1f} s (wait {t - 1.0:.1f} s)")
print("SRS DC-05 oracle: P1 (ETA 6 s) in both runs. Any other car or a longer wait is a deviation.")
