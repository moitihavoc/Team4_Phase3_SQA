"""F-44: car_id is never validated; commands for cars that do not exist answer ok: true.

Run from the repo root:
    python qa/probes/api/f44_unknown_car.py

Expected (SRS 7.7: passenger input is validated; SEN-01: readings belong to a unique car_id;
Team 3's own rule in api/commands.py hall_call_problem, UI-02: a request that can never be
served must not be shown as accepted): a car command for "P9", "" or a 2 MB id is refused with
a reason; no operator alert is raised for a car that does not exist.
"""

from _harness import advance, header, make

COMMANDS = [
    ("/alarm", {}),
    ("/door", {"role": "PASSENGER", "open": True}),
    ("/destination", {"role": "PASSENGER", "passenger_id": "A", "floor": 5}),
    ("/passenger/board", {"role": "OPERATOR", "passenger_id": "A", "weight_kg": 70.0}),
    ("/fault", {"role": "OPERATOR", "kind": "MOTION_SERIOUS"}),
    ("/maintenance", {"role": "MAINTAINER", "on": True}),
    ("/recovery", {"role": "SUPERVISOR"}),
]


def main() -> None:
    header("F-44 commands for cars that do not exist")
    print("expected: refused with a reason (e.g. UNKNOWN_ID); no alert for a non-existent car\n")
    for car_id in ("P9", "", "p1"):
        spy, client = make()
        advance(spy, 1)
        replies = []
        for path, body in COMMANDS:
            res = client.post(path, json={**body, "car_id": car_id})
            replies.append(f"{path} {res.status_code} ok={res.json()['ok']}")
        advance(spy, 2)
        alerts = [(a["kind"], a["car_id"]) for a in spy.runner.snapshot()["alerts"]]
        print(f"car_id={car_id!r}: " + "; ".join(replies))
        print(f"    operator alerts now: {alerts}")
    print()
    print("## an anonymous /alarm with a 2 MB car_id, five times")
    spy, client = make()
    advance(spy, 1)
    size0 = len(client.get("/snapshot").content)
    for _ in range(5):
        client.post("/alarm", json={"car_id": "Z" * (2 * 1024 * 1024)})
    advance(spy, 1)
    size1 = len(client.get("/snapshot").content)
    print(
        f"snapshot size before: {size0:,} bytes; after: {size1:,} bytes "
        "(pushed to every /ws client after every processed timestamp)"
    )
    print()
    print("## destination floors out of range (passenger A boarded in P2)")
    spy, client = make()
    advance(spy, 1)
    client.post("/door", json={"role": "PASSENGER", "car_id": "P2", "open": True})
    advance(spy, 2)
    client.post(
        "/passenger/board",
        json={"role": "OPERATOR", "car_id": "P2", "passenger_id": "A", "weight_kg": 70.0},
    )
    advance(spy, 0.5)
    for floor in (0, 41, -3):
        res = client.post(
            "/destination",
            json={"role": "PASSENGER", "car_id": "P2", "passenger_id": "A", "floor": floor},
        )
        print(
            f"/destination floor={floor}: HTTP {res.status_code} ok={res.json()['ok']} "
            "(the Cabin later rejects it FLOOR_OUT_OF_RANGE in the event log only)"
        )


if __name__ == "__main__":
    main()
