"""B-03 The same Hall Call pressed again: while active, while the car stands open, after service.

Requirement: REQ-02, DC-01, SAF-04 (also AC-003-2).
EXPECTED (written before running): AT-01 fleet (P1 idle at 31). 27/DOWN pressed at t=0, 3 and 5.
REQ-02: the presses at 3 and 5 return the existing request_id (duplicate), create no second
owner and keep created_at = 0; the call is served once, by one car. A press at t=10, while P1
still stands at 27 with its doors open after serving it (served at 8), is a new request (the
old one is no longer active) and must not be lost: it is served. A press at t=60, long after,
is again a new request and is served. No request is ever owned by two cars.

Run from the repo root:  python qa/probes/scenarios/B03_duplicate_presses.py
"""

from _probe import call, events, expect, run, verdict

from contracts.config import CARS
from contracts.enums import Direction
from contracts.messages import CabinInit, HallCallAck, HallCallPressed, ServiceEvent
from simulation.scenario import Scenario

times = (0.0, 3.0, 5.0, 10.0, 60.0)
scenario = Scenario(
    name="B-03",
    description="27/DOWN pressed at 0, 3, 5 (active), 10 (car open at 27) and 60",
    fleet=(CabinInit(car_id="P1", floor=31),)
    + tuple(CabinInit(car_id=c, floor=1) for c in CARS if c != "P1"),
    inputs=tuple(HallCallPressed(t_sim=t, floor=27, direction=Direction.DOWN) for t in times),
    duration_s=120.0,
)

e = run("B-03", scenario)
acks = events(e, HallCallAck)
by_t = {a.t_sim: a for a in acks}
first = by_t[0.0].request_id
expect("t=3 and t=5 return the existing id as duplicates",
       all(by_t[t].request_id == first and by_t[t].duplicate for t in (3.0, 5.0)))
snap = e.snapshot()
expect("created_at of the first request kept at 0", call(snap, first)["created_at"] == 0.0)
served = events(e, ServiceEvent, event="HALL_CALL_SERVED")
ids = [s.ref_id for s in served]
expect("first request served exactly once", ids.count(first) == 1)
for t in (10.0, 60.0):
    rid = by_t[t].request_id
    expect(f"press at t={t:g} accepted as a new request ({rid})",
           by_t[t].accepted and rid != first and not by_t[t].duplicate)
    c = call(snap, rid) if rid else None
    expect(f"press at t={t:g} is served (end status {c and c['status']})",
           c is not None and c["status"] == "SERVED")
verdict()
