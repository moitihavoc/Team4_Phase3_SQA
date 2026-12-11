"""B-11 Two MEDICAL missions submitted in the same instant.

Requirement: SAF-04, MED-02, MED-04, EMG-05, SIM-04 (deterministic order).
EXPECTED (written before running):
(a) Only P2 (idle at 12) is medical-capable and in service; P1, P3, P4 in MAINTENANCE, G1 at 3.
MEDICAL 2->30 (MS-0001) and MEDICAL 5->20 (MS-0002) both at t=0. The first submitted is taken
first (SIM-04): MS-0001 is RESERVED on P2. A car is never given two missions: MS-0002 is not
reserved on P2 while MS-0001 is active; it shows UNAVAILABLE with an alert (MED-04, EMG-05),
and is re-evaluated when P2 is free again (MS-0001 loaded at 22, unloaded at 84, as in
AT-03), then RESERVED on P2.
(b) P1 idle at 36 and P2 idle at 12 both in service: the two missions go to two different
cars, one each.

Run from the repo root:  python qa/probes/scenarios/B11_conflicting_missions.py
"""

from _probe import events, expect, make, report, verdict

from contracts.enums import CabinMode, MissionAction, MissionType, Role
from contracts.messages import CabinInit, MissionLoadConfirmed, MissionRequest, MissionStatusUpdate
from simulation.scenario import Scenario

missions = (
    MissionRequest(t_sim=0.0, role=Role.MEDICAL_COORDINATOR, mission_type=MissionType.MEDICAL,
                   origin=2, destination=30),
    MissionRequest(t_sim=0.0, role=Role.MEDICAL_COORDINATOR, mission_type=MissionType.MEDICAL,
                   origin=5, destination=20),
)
M = CabinMode.MAINTENANCE

a_sc = Scenario(
    name="B-11a",
    description="P2 only: two MEDICAL at t=0 (2->30, 5->20)",
    fleet=(CabinInit(car_id="P1", floor=36, mode=M), CabinInit(car_id="P2", floor=12),
           CabinInit(car_id="P3", floor=5, mode=M), CabinInit(car_id="P4", floor=28, mode=M),
           CabinInit(car_id="G1", floor=3)),
    inputs=missions + (
        MissionLoadConfirmed(t_sim=22.0, mission_id="MS-0001", car_id="P2",
                             action=MissionAction.LOADED),
        MissionLoadConfirmed(t_sim=84.0, mission_id="MS-0001", car_id="P2",
                             action=MissionAction.UNLOADED),
    ),
    duration_s=200.0,
)
a = make("B-11a", a_sc)
a.advance_to(a.end_t)
report("B-11a", a)
st = events(a, MissionStatusUpdate)
res = [(s.t_sim, s.mission_id, s.car_id) for s in st if s.status == "RESERVED"]
done1 = next((s.t_sim for s in st if s.mission_id == "MS-0001" and s.status == "COMPLETED"), None)
print("   RESERVED:", res, " MS-0001 completed at", done1)
expect("(a) MS-0001 reserved on P2 first", bool(res) and res[0][1:] == ("MS-0001", "P2"))
expect("(a) MS-0002 never on P2 while MS-0001 is active",
       done1 is not None and not any(m == "MS-0002" and t < done1 for t, m, _ in res))
expect("(a) MS-0002 UNAVAILABLE with an alert",
       any(s.mission_id == "MS-0002" and s.status == "UNAVAILABLE" for s in st)
       and any(al["kind"] == "UNAVAILABLE" for al in a.snapshot()["alerts"]))
expect("(a) MS-0002 reserved on P2 after MS-0001 completes",
       any(m == "MS-0002" and c == "P2" and done1 is not None and t >= done1 for t, m, c in res))

b_sc = Scenario(
    name="B-11b",
    description="P1 at 36 and P2 at 12: two MEDICAL at t=0",
    fleet=(CabinInit(car_id="P1", floor=36), CabinInit(car_id="P2", floor=12),
           CabinInit(car_id="P3", floor=5, mode=M), CabinInit(car_id="P4", floor=28, mode=M),
           CabinInit(car_id="G1", floor=3)),
    inputs=missions,
    duration_s=60.0,
)
b = make("B-11b", b_sc)
b.advance_to(b.end_t)
report("B-11b", b)
resb = {s.mission_id: s.car_id for s in events(b, MissionStatusUpdate) if s.status == "RESERVED"}
print("   RESERVED:", resb)
expect("(b) both missions reserved, on two different cars",
       len(resb) == 2 and len(set(resb.values())) == 2)
verdict()
