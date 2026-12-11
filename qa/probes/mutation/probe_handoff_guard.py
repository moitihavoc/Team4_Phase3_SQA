"""D-2 probe: the two handoff guards no Team 3 test executes. Owner: Cuong, WS-D.

`cabin/cabin.py:778` and `:780` (`_check_handoff`) refuse the mission handoff when the load
evidence conflicts or a sensor is invalid. Coverage shows neither line ever runs in their suite.
Expected, from SRS SEN-05 / SEN-06 (written before the run): an empty car whose load sensor or
sensor agreement has failed is NOT proof of emptiness, so there is no HANDOFF_OK while the fault
is active, the mission stays DRAINING or HOLD_PENDING_REVIEW, and the operator is notified; once
the fault is cleared the handoff may go ahead. From the repo root:

    python qa/probes/mutation/probe_handoff_guard.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from contracts.enums import FaultKind, ServiceEventType  # noqa: E402
from contracts.messages import (  # noqa: E402
    Alert,
    CabinInit,
    FaultCleared,
    FaultInjected,
    MissionStatusUpdate,
    Passenger,
    PassengerExit,
    ServiceEvent,
)
from tests.cabin.cabin_helpers import bus_with, dest, dropoff, pickup, propose  # noqa: E402

FAULT_AT, EXIT_AT, CLEARED_AT = 45.2, 46.0, 80.0


def run(kind: FaultKind | None) -> bool:
    """P1 drains PAX-1 at floor 5 (arrives t=44) before a freight mission from 1 to 30."""
    rider = Passenger(passenger_id="PAX-1", weight_kg=75.0, destination=5)
    bus, _ = bus_with(CabinInit(car_id="P1", floor=27, passengers=(rider,)))
    route = [dest(5, "PAX-1"), pickup(1), dropoff(30)]
    propose(bus, 0.0, route, 0, mission_id="MS-1", exclusive=True)
    bus.inject(PassengerExit(t_sim=EXIT_AT, car_id="P1", passenger_id="PAX-1"))
    if kind is not None:
        bus.inject(FaultInjected(t_sim=FAULT_AT, car_id="P1", kind=kind))
        bus.inject(FaultCleared(t_sim=CLEARED_AT, car_id="P1", kind=kind))
    bus.run_until(130.0)
    handoffs = [e.t_sim for e in bus.select(ServiceEvent, event=ServiceEventType.HANDOFF_OK)]
    print(f"{kind.value if kind else 'no fault'}:")
    print(f"    HANDOFF_OK at  : {handoffs}")
    statuses = [(u.t_sim, u.status.value) for u in bus.select(MissionStatusUpdate)]
    alerts = [(a.t_sim, a.kind.value) for a in bus.select(Alert)]
    print(f"    mission status : {statuses}")
    print(f"    alerts         : {alerts}")
    if kind is None:
        return handoffs == [EXIT_AT]
    return bool(handoffs) and min(handoffs) >= CLEARED_AT and bool(alerts)


if __name__ == "__main__":
    kinds = (None, FaultKind.LOAD_SENSOR, FaultKind.SENSOR_CONFLICT)
    ok = all([run(kind) for kind in kinds])
    print("RESULT:", "as the SRS requires" if ok else "DEVIATION from SEN-05 / SEN-06")
