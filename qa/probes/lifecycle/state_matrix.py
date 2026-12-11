"""Exercise five lifecycle controls from each of the three session states."""

import asyncio

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import AT01_POSITIONS, OPERATOR, read_state

TRACE = "qa/evidence/C3-valid-replay-trace.jsonl"
COMMANDS = {
    "start": {},
    "pause": {},
    "reset": {"scenario": "AT-01", "seed": 7},
    "replay": {"trace": TRACE, "seed": 7},
    "speed": {"factor": 2},
}


async def check_cell(command, initial):
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-01", seed=0)
    transport = httpx.ASGITransport(app=create_app(runner), raise_app_exceptions=False)

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        if initial != "PAUSED":
            start = await client.post("/sim/start", json=OPERATOR)
            assert start.status_code == 200 and start.json()["ok"], "Setup START failed"
            runner.tick(80.0 if initial == "STOPPED" else 1.0)

        before = await read_state(client)
        assert before["state"] == initial, f"Setup reached {before['state']}"
        response = await client.post(
            f"/sim/{command}", json={**OPERATOR, **COMMANDS[command]}
        )
        print(f"  HTTP {response.status_code} {response.text}")
        after = await read_state(client)
        runner.tick(1.0)
        later = await read_state(client)
        print("  Before:", before)
        print("  After: ", after)
        print("  Tick:  ", later)

        if initial == "STOPPED" and command in ("start", "pause"):
            return "OBSERVED"

        assert response.status_code == 200 and response.json()["ok"] is True
        if command == "reset":
            assert after["seed"] == 7 and after["time"] == 0
            assert after["positions"] == AT01_POSITIONS
        elif command == "replay":
            assert response.json()["id"] == "IDENTICAL"
            assert after["state"] == "STOPPED" and after["time"] == 80
            assert after["seed"] == 7 and after["positions"]["P1"] == 5
        else:
            expected_state = {"start": "RUNNING", "pause": "PAUSED"}.get(command, initial)
            assert after == {**before, "state": expected_state}
            if expected_state == "RUNNING":
                increment = 2 if command == "speed" else 1
                assert later["state"] == "RUNNING"
                assert later["time"] == after["time"] + increment
            else:
                assert later == after
        return "PASS"


async def main():
    counts = {"PASS": 0, "OBSERVED": 0, "FAIL": 0}
    for command in COMMANDS:
        for initial in ("PAUSED", "RUNNING", "STOPPED"):
            print(f"\n{command.upper()} from {initial}")
            try:
                result = await check_cell(command, initial)
            except Exception as error:
                result = "FAIL"
                print(f"  {type(error).__name__}: {error}")
            counts[result] += 1
            print("  Verdict:", result)
    print("\nMatrix summary:", counts)
    if counts["FAIL"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
