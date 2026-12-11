"""C-3: observe a repeated operator START in an already running session."""

import asyncio

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR, read_state


async def run() -> None:
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-01", seed=7)
    transport = httpx.ASGITransport(app=create_app(runner))

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        first = await client.post("/sim/start", json=OPERATOR)
        first.raise_for_status()
        assert first.json()["ok"] is True
        runner.tick(1.0)

        before = await read_state(client)
        print("Before second START:", before)
        assert before["state"] == "RUNNING" and before["time"] == 1
        assert before["seed"] == 7
        assert set(before["positions"]) == {"P1", "P2", "P3", "P4", "G1"}

        second = await client.post("/sim/start", json=OPERATOR)
        print("Second START response:", second.status_code, second.text)

        after = await read_state(client)
        print("Immediately after second START:", after)
        assert after == before, "State, clock, seed or cabin positions changed"

        runner.tick(1.0)
        later = await read_state(client)
        print("After one more second:", later)
        assert later["state"] == "RUNNING" and later["time"] == 2
        print("PASS: the repeated START preserved the session and the clock advanced to 2 s.")


if __name__ == "__main__":
    asyncio.run(run())
