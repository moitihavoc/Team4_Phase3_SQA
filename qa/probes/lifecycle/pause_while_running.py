"""C-3: verify that PAUSE freezes the clock and cabin positions (SIM-02)."""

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
        start = await client.post("/sim/start", json=OPERATOR)
        start.raise_for_status()
        assert start.json()["ok"] is True
        runner.tick(1.0)

        before = await read_state(client)
        print("Before PAUSE:", before)
        assert before["state"] == "RUNNING" and before["time"] == 1
        assert before["seed"] == 7
        assert set(before["positions"]) == {"P1", "P2", "P3", "P4", "G1"}

        pause = await client.post("/sim/pause", json=OPERATOR)
        print("PAUSE response:", pause.status_code, pause.text)
        pause.raise_for_status()
        assert pause.json()["ok"] is True

        paused = await read_state(client)
        print("Immediately after PAUSE:", paused)
        assert paused["state"] == "PAUSED"
        assert paused["time"] == before["time"], "Clock changed when PAUSE was issued"
        assert paused["positions"] == before["positions"], "A cabin moved when PAUSE was issued"

        runner.tick(1.0)
        later = await read_state(client)
        print("After one runner tick while PAUSED:", later)
        assert later["state"] == "PAUSED"
        assert later["time"] == paused["time"], "Clock advanced while PAUSED"
        assert later["positions"] == paused["positions"], "A cabin moved while PAUSED"
        print("PASS: the paused snapshots remained readable; clock and cabin positions held.")


if __name__ == "__main__":
    asyncio.run(run())
