"""B-08 Overload arriving exactly when the doors start to close.

Requirement: SEN-03, CB-02, CB-05, SAF-01, SIM-04 (safety input before same-time movement).
EXPECTED (written before running): P2 empty at floor 1 (other cars in MAINTENANCE). The door
is opened, 13 passengers of 75 kg board (975 kg, legal) and one presses floor 20. A 14th
passenger (75 kg, total 1050 kg) boards at three instants around the door-close timer T
(found by a dry run): T - 0.001 s (door still OPEN), exactly T, and T + 0.5 s (CLOSING).
SEN-03 / SAF-01: the car must never move with more than 1000 kg. If the 14th boarding is
taken, P2 must hold in OVERLOAD_HOLD with doors held (CB-05) and never depart; if it is not
taken (doors no longer open), P2 may leave with 975 kg. In no variant may P2 move overloaded.

Run from the repo root:  python qa/probes/scenarios/B08_overload_at_door_close.py
"""

from _probe import car, events, expect, make, report, verdict

from contracts.config import CARS
from contracts.enums import CabinMode
from contracts.messages import (
    CabinDestinationPressed,
    CabinInit,
    CabinTelemetry,
    DoorRequest,
    PassengerBoard,
    ServiceEvent,
)
from simulation.scenario import Scenario


def scenario(t14: float | None) -> Scenario:
    boards = tuple(
        PassengerBoard(t_sim=1.5, car_id="P2", passenger_id=f"PAX-{i:02d}", weight_kg=75.0)
        for i in range(1, 14)
    )
    extra = () if t14 is None else (
        PassengerBoard(t_sim=t14, car_id="P2", passenger_id="PAX-14", weight_kg=75.0),)
    return Scenario(
        name="B-08",
        description=f"P2 at 1: 13 x 75 kg board at 1.5, 14th at t={t14}",
        fleet=(CabinInit(car_id="P2", floor=1),)
        + tuple(CabinInit(car_id=c, floor=1, mode=CabinMode.MAINTENANCE)
                for c in CARS if c != "P2"),
        inputs=(DoorRequest(t_sim=0.0, car_id="P2", open=True),) + boards
        + (CabinDestinationPressed(t_sim=2.0, car_id="P2", floor=20, passenger_id="PAX-01"),)
        + extra,
        duration_s=60.0,
    )


dry = make("B-08-dry", scenario(None))
dry.advance_to(dry.end_t)
T = events(dry, ServiceEvent, car="P2", event="DOOR_CLOSING")[0].t_sim
print(f"dry run: P2 starts closing at T={T:g} s")

for tag, t14 in (("a", T - 0.001), ("b", T), ("c", T + 0.5)):
    e = make(f"B-08{tag}", scenario(t14))
    e.advance_to(e.end_t)
    report(f"B-08{tag}", e)
    boarded = any(m.passenger_id == "PAX-14"
                  for m in events(e, ServiceEvent, car="P2", event="PASSENGER_BOARDED"))
    over_moving = [m for m in events(e, CabinTelemetry, car="P2") if m.moving and m.load_kg > 1000]
    print(f"   14th at t={t14:g}: boarded={boarded}")
    expect(f"[{tag}] P2 never moves with more than 1000 kg", not over_moving)
    if boarded:
        expect(f"[{tag}] 14th boarded: P2 holds in OVERLOAD_HOLD at floor 1",
               car(e.snapshot(), "P2")["mode"] == "OVERLOAD_HOLD"
               and not events(e, ServiceEvent, car="P2", event="CAR_DEPARTED"))
verdict()
