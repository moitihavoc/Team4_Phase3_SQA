"""F-40: a negative passenger weight hides an overload; the car leaves with 1120 kg aboard.

Run from the repo root:
    python qa/probes/api/f40_negative_weight.py

Scenario AT-01, car P2 empty at floor 1. Its doors are opened with /door, then 14 passengers of
80 kg (1120 kg) board via /passenger/board, one presses floor 20. Three runs differ only in an
extra boarding sent first: none / "GHOST" with weight_kg = -1000 / "GHOST" with weight_kg = 0.

Expected (SRS 7.5: an invalid reading "must never be silently turned into a safe value";
load/overload row: "block departure above MAX_LOAD"; SEN-03 / CB-02: no motion above 1000 kg;
SEN-06: conflicting passenger count and load are not resolved by a low load reading): the
-1000 kg reading is refused, and P2 stays in OVERLOAD_HOLD at floor 1 in every run.
"""

from _harness import advance, car, header, make

PASSENGERS = 14
KG = 80.0


def run(ghost: float | None) -> None:
    spy, client = make("AT-01")
    advance(spy, 1)
    client.post("/door", json={"role": "PASSENGER", "car_id": "P2", "open": True})
    advance(spy, 2)
    ghost_reply = None
    if ghost is not None:
        ghost_reply = client.post(
            "/passenger/board",
            json={"role": "OPERATOR", "car_id": "P2", "passenger_id": "GHOST", "weight_kg": ghost},
        ).json()
    for i in range(PASSENGERS):
        client.post(
            "/passenger/board",
            json={"role": "OPERATOR", "car_id": "P2", "passenger_id": f"R{i:02d}", "weight_kg": KG},
        )
    advance(spy, 0.5)
    client.post(
        "/destination",
        json={"role": "PASSENGER", "car_id": "P2", "passenger_id": "R00", "floor": 20},
    )
    advance(spy, 30)
    p2 = car(spy, "P2")
    label = "no ghost" if ghost is None else f"ghost weight_kg={ghost:g}"
    print(f"{label:24} ghost reply={ghost_reply}")
    print(
        f"{'':24} t={spy.runner.engine.now:.1f} P2 position={p2['position']} mode={p2['mode']} "
        f"door={p2['door']} passengers={p2['passengers']} modeled load_kg={p2['load_kg']}"
    )
    print(
        f"{'':24} real load of the {PASSENGERS} passengers: {PASSENGERS * KG:g} kg "
        f"(MAX_LOAD 1000 kg)"
    )


def main() -> None:
    header("F-40 negative passenger weight hides an overload")
    print("expected: P2 refuses to move (OVERLOAD_HOLD at floor 1) in all three runs;")
    print("          the -1000 kg reading is refused, not used\n")
    for ghost in (None, -1000.0, 0.0):
        run(ghost)
        print()


if __name__ == "__main__":
    main()
