"""B-07 G1 given a passenger mission: MEDICAL request when only the goods car G1 is in service.

Requirement: MED-01, MED-04, EMG-05, CC-02 (also AC-011-2, AC-013-2); 1.4 scope.
EXPECTED (written before running): P1-P4 in MAINTENANCE, G1 idle at 3. At t=0 a
MEDICAL_COORDINATOR asks for MEDICAL 2->30; at t=1 a passenger presses 10/UP.
MED-01: G1 is not medical-capable, so it is excluded (NOT_CAPABLE) and never reserved;
MED-04 / AC-011-2: the mission stays visible as UNAVAILABLE and an UNAVAILABLE alert is
raised; G1 does not serve the ordinary call either. At t=30 a SUPERVISOR returns P2 to
service: MED-04 says the mission is re-evaluated "upon fleet-state change", so it becomes
RESERVED on P2 and P2 goes to floor 2.

Run from the repo root:  python qa/probes/scenarios/B07_medical_with_only_g1.py
"""

from _probe import events, expect, run, verdict

from contracts.enums import CabinMode, Direction, MissionType, Role
from contracts.messages import (
    CabinInit,
    HallCallPressed,
    MissionRequest,
    MissionStatusUpdate,
    RecoveryRequest,
    ServiceEvent,
)
from simulation.scenario import Scenario

floors = {"P1": 36, "P2": 12, "P3": 5, "P4": 28}
scenario = Scenario(
    name="B-07",
    description="P1-P4 in MAINTENANCE, G1 at 3: MEDICAL 2->30 at 0, 10/UP at 1, P2 back at 30",
    fleet=tuple(CabinInit(car_id=c, floor=f, mode=CabinMode.MAINTENANCE) for c, f in floors.items())
    + (CabinInit(car_id="G1", floor=3),),
    inputs=(
        MissionRequest(t_sim=0.0, role=Role.MEDICAL_COORDINATOR, mission_type=MissionType.MEDICAL,
                       origin=2, destination=30),
        HallCallPressed(t_sim=1.0, floor=10, direction=Direction.UP),
        RecoveryRequest(t_sim=30.0, car_id="P2", role=Role.SUPERVISOR),
    ),
    duration_s=120.0,
)

e = run("B-07", scenario)
snap = e.snapshot()
st = events(e, MissionStatusUpdate)
expect("mission UNAVAILABLE before P2 returns",
       any(s.status == "UNAVAILABLE" and s.t_sim < 30 for s in st))
cands = [c for s in st for c in s.candidates if c.car_id == "G1"]
expect("G1 excluded as NOT_CAPABLE",
       bool(cands) and all(c.excluded == "NOT_CAPABLE" for c in cands))
expect("UNAVAILABLE alert raised", any(a["kind"] == "UNAVAILABLE" for a in snap["alerts"]))
expect("G1 never reserved for the mission", not any(s.car_id == "G1" for s in st))
expect("G1 never serves the ordinary call",
       not any(s.car_id == "G1" for s in events(e, ServiceEvent, event="HALL_CALL_SERVED")))
expect("mission RESERVED on P2 after P2 returns",
       any(s.status == "RESERVED" and s.car_id == "P2" and s.t_sim >= 30 for s in st))
expect("P2 reaches floor 2",
       any(a.floor == 2 for a in events(e, ServiceEvent, car="P2", event="CAR_ARRIVED")))
verdict()
