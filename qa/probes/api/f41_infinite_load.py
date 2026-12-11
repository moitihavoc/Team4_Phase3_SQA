"""F-41: two finite weights sum to inf; GET /snapshot fails and the UI stream becomes invalid JSON.

Run from the repo root:
    python qa/probes/api/f41_infinite_load.py

Expected (api/commands.py docstring: NaN / Infinity are refused because they "would poison
module state and make the snapshot invalid JSON"; SRS UI-01 / UI-05: the fleet view and console
show the cars and session state): no accepted input can put a non-finite number into module
state; GET /snapshot keeps answering 200 with valid JSON.
"""

import json

from _harness import advance, header, make


def main() -> None:
    header("F-41 finite weights that sum to infinity")
    print("expected: GET /snapshot answers 200 with standard JSON after any accepted input\n")
    spy, client = make("AT-01")
    advance(spy, 1)
    client.post("/door", json={"role": "PASSENGER", "car_id": "P2", "open": True})
    advance(spy, 2)
    before = client.get("/snapshot")
    print(f"before: GET /snapshot -> HTTP {before.status_code}")
    for pid in ("HEAVY-1", "HEAVY-2"):
        res = client.post(
            "/passenger/board",
            json={"role": "OPERATOR", "car_id": "P2", "passenger_id": pid, "weight_kg": 1e308},
        )
        print(f"/passenger/board {pid} weight_kg=1e308 -> HTTP {res.status_code} {res.json()}")
    advance(spy, 2)
    load = spy.runner.engine.snapshot()["cars"][1]["load_kg"]
    print(f"P2 modeled load_kg in module state: {load}")

    client_500 = type(client)(client.app, raise_server_exceptions=False)
    after = client_500.get("/snapshot")
    print(f"after:  GET /snapshot -> HTTP {after.status_code} {after.text[:60]!r}")

    with client.websocket_connect("/ws") as ws:
        text = ws.receive_text()
    try:
        json.loads(text, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
        print("after:  WS /ws push is standard JSON")
    except ValueError as err:
        print(
            f"after:  WS /ws push contains the non-JSON token {err} "
            "(browser JSON.parse throws: web/app.js line 153 renders nothing)"
        )

    advance(spy, 30)
    still = client_500.get("/snapshot")
    print(f"30 s later: GET /snapshot -> HTTP {still.status_code} (stays broken until /sim/reset)")


if __name__ == "__main__":
    main()
