"""B-01 Hall Calls outside floors 1-40 and outward terminal calls.

Requirement: SYS-03 (also AC-003-3, 9.3).
EXPECTED (written before running): SYS-03 "shall reject a floor request outside floors 1-40 and
shall reject outward-facing terminal Hall Calls (DOWN at floor 1 and UP at floor 40)".
So: floor 0, 41 and -1 rejected (FLOOR_OUT_OF_RANGE); 1/DOWN and 40/UP rejected
(TERMINAL_DIRECTION); 1/UP and 40/DOWN accepted and served. No car moves for a rejected call.

Run from the repo root:  python qa/probes/scenarios/B01_floor_out_of_range.py
"""

from _probe import run

from contracts.config import CARS
from contracts.enums import Direction
from contracts.messages import CabinInit, HallCallPressed
from simulation.scenario import Scenario

calls = [
    (0, Direction.UP),
    (41, Direction.DOWN),
    (-1, Direction.UP),
    (1, Direction.DOWN),
    (40, Direction.UP),
    (1, Direction.UP),
    (40, Direction.DOWN),
]

scenario = Scenario(
    name="B-01",
    description="Hall Calls at 0, 41, -1, 1/DOWN, 40/UP (reject) and 1/UP, 40/DOWN (accept)",
    fleet=tuple(CabinInit(car_id=c, floor=20) for c in CARS),
    inputs=tuple(
        HallCallPressed(t_sim=float(i), floor=f, direction=d) for i, (f, d) in enumerate(calls)
    ),
    duration_s=120.0,
)

run("B-01", scenario)
