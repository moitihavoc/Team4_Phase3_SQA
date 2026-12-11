"""Check SRS SIM-03: reset a completed AT-01 session through the HTTP API."""

import asyncio

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import AT01_POSITIONS, OPERATOR, read_state


async def run():
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-01", seed=0)
    transport = httpx.ASGITransport(app=create_app(runner))

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        start = await client.post("/sim/start", json=OPERATOR)
        start.raise_for_status()
        assert start.json()["ok"] is True
        runner.tick(80.0)

        before = await read_state(client)
        print("Before reset:", before)
        assert before["state"] == "STOPPED" and before["time"] == 80
        assert before["seed"] == 0 and before["positions"]["P1"] == 5

        reset = await client.post(
            "/sim/reset", json={**OPERATOR, "scenario": "AT-01", "seed": 7}
        )
        print("Reset response:", reset.status_code, reset.text)
        assert reset.status_code == 200 and reset.json()["ok"] is True

        after = await read_state(client)
        print("After reset:", after)
        assert after["time"] == 0 and after["seed"] == 7
        assert after["positions"] == AT01_POSITIONS
        print("PASS: reset from STOPPED restored the AT-01 fleet, clock and seed.")


if __name__ == "__main__":
    asyncio.run(run())
