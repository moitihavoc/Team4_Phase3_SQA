"""F-65 probe: two safety guards whose removal no Team 3 test notices. Owner: Cuong, WS-D.

Mutations G06 and G11 each delete one guard from `cabin/cabin.py` and all 671 tests still pass.
This probe shows the two guards do matter: it loads Cabin twice, as written and with the guard
removed (in memory, the file is not touched), and plays the same situation on both.
Expected, from the SRS (written before the run):
  EMG-02 / DOOR-05: in FAULT_HOLD "normal door opening" is inhibited, so the door-open button of
      a faulted car standing at a landing does nothing.
  SEN-02 / SEN-05: with a sensor conflict active, emptiness is not proven, so no HANDOFF_OK.
From the repo root:

    python qa/probes/mutation/probe_untested_guards.py
"""

import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

from mutations import GUARDS  # noqa: E402

from contracts.enums import FaultKind, ServiceEventType  # noqa: E402
from contracts.messages import (  # noqa: E402
    CabinInit,
    DoorRequest,
    FaultInjected,
    Passenger,
    PassengerExit,
    ServiceEvent,
)
from tests.cabin.cabin_helpers import dest, dropoff, pickup, propose  # noqa: E402
from tests.contract.helpers import make_bus  # noqa: E402


def cabin_class(mutation_id: str | None):
    """The Cabin class of cabin/cabin.py, with one guard removed if an ID is given."""
    source = (ROOT / "cabin" / "cabin.py").read_text(encoding="utf-8")
    if mutation_id is not None:
        m = next(m for m in GUARDS if m.id == mutation_id)
        assert source.count(m.old) == 1
        source = source.replace(m.old, m.new)
    name = f"cabin_{mutation_id or 'original'}"
    module = types.ModuleType(name)
    sys.modules[name] = module  # dataclasses look their module up by name
    exec(compile(source, name, "exec"), module.__dict__)
    return module.Cabin


def door_button_in_fault_hold(cabin) -> list[float]:
    """P1 idle at floor 12, serious fault at 1 s, a passenger presses door-open at 2 s."""
    bus = make_bus(cabin(CabinInit(car_id="P1", floor=12)))
    bus.inject(FaultInjected(t_sim=1.0, car_id="P1", kind=FaultKind.MOTION_SERIOUS))
    bus.inject(DoorRequest(t_sim=2.0, car_id="P1", open=True))
    bus.run_until(10.0)
    return [e.t_sim for e in bus.select(ServiceEvent, event=ServiceEventType.DOOR_OPENED)]


def handoff_with_sensor_conflict(cabin) -> list[float]:
    """P1 drains PAX-1 at floor 5 (t=44) before freight 1 to 30; sensors conflict from 45.2 s."""
    rider = Passenger(passenger_id="PAX-1", weight_kg=75.0, destination=5)
    bus = make_bus(cabin(CabinInit(car_id="P1", floor=27, passengers=(rider,))))
    route = [dest(5, "PAX-1"), pickup(1), dropoff(30)]
    propose(bus, 0.0, route, 0, mission_id="MS-1", exclusive=True)
    bus.inject(FaultInjected(t_sim=45.2, car_id="P1", kind=FaultKind.SENSOR_CONFLICT))
    bus.inject(PassengerExit(t_sim=46.0, car_id="P1", passenger_id="PAX-1"))
    bus.run_until(80.0)
    return [e.t_sim for e in bus.select(ServiceEvent, event=ServiceEventType.HANDOFF_OK)]


if __name__ == "__main__":
    cases = (
        ("G06", "EMG-02, DOOR-05", "doors opened in FAULT_HOLD at", door_button_in_fault_hold),
        (
            "G11",
            "SEN-02, SEN-05",
            "HANDOFF_OK while sensors conflict at",
            handoff_with_sensor_conflict,
        ),
    )
    for mutation_id, srs, what, play in cases:
        print(f"{mutation_id} ({srs}): {what}")
        print("    expected      : []")
        print(f"    code as is    : {play(cabin_class(None))}")
        print(f"    guard removed : {play(cabin_class(mutation_id))}")
