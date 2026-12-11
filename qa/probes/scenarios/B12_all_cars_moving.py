"""B-12 New Hall Calls while all four passenger cars are moving.

Requirement: SIM-05, REQ-01, CC-02.
EXPECTED (written before running): P1 at 1 and P2 at 2 each carry a passenger to 40; P3 at 40
and P4 at 39 each carry one to 1; G1 in MAINTENANCE. At t=10 all four are moving. 20/UP and
20/DOWN are pressed at t=10. SIM-05: both are accepted (request ids given), the scheduler may
report them PENDING if no route is immediately feasible, and both are served in the end.

Run from the repo root:  python qa/probes/scenarios/B12_all_cars_moving.py
"""

from _probe import call, events, expect, make, report, verdict

from contracts.enums import CabinMode, Direction
from contracts.messages import CabinInit, HallCallAck, HallCallPressed, Passenger, ServiceEvent
from simulation.scenario import Scenario


def loaded(c, floor, dest):
    return CabinInit(car_id=c, floor=floor,
                     passengers=(Passenger(passenger_id=f"X-{c}", destination=dest),))


scenario = Scenario(
    name="B-12",
    description="P1-P4 all moving; 20/UP and 20/DOWN pressed at t=10",
    fleet=(loaded("P1", 1, 40), loaded("P2", 2, 40), loaded("P3", 40, 1), loaded("P4", 39, 1),
           CabinInit(car_id="G1", floor=1, mode=CabinMode.MAINTENANCE)),
    inputs=(HallCallPressed(t_sim=10.0, floor=20, direction=Direction.UP),
            HallCallPressed(t_sim=10.0, floor=20, direction=Direction.DOWN)),
    duration_s=240.0,
)

e = make("B-12", scenario)
e.advance_to(10.5)
moving = {m.car_id for m in events(e, ServiceEvent, event="CAR_DEPARTED")}
arrived = {m.car_id for m in events(e, ServiceEvent, event="CAR_ARRIVED")}
expect("all four passenger cars are moving at t=10", moving - arrived == {"P1", "P2", "P3", "P4"})
acks = events(e, HallCallAck)
expect("both calls accepted with a request id",
       len(acks) == 2 and all(a.accepted and a.request_id for a in acks))
mid = e.snapshot()
print("   at t=10.5:",
      [(c["request_id"], c["floor"], c["direction"], c["status"], c["owner"])
       for c in mid["calls"]])
e.advance_to(e.end_t)
report("B-12", e)
end = e.snapshot()
expect("both calls served", all(call(end, a.request_id)["status"] == "SERVED" for a in acks))
verdict()
