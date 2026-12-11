"""C-3: replay the known AT-01 trace through the operator HTTP API."""

import asyncio
from pathlib import Path

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR, read_state

TRACE = Path("qa/evidence/C3-valid-replay-trace.jsonl")


async def run() -> None:
    assert TRACE.is_file(), f"Missing saved trace: {TRACE}"

    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-03", seed=3)
    transport = httpx.ASGITransport(app=create_app(runner))

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        before = await read_state(client)
        print("Before replay:", before)
        assert before["seed"] == 3 and before["time"] == 0

        request = {**OPERATOR, "trace": TRACE.as_posix(), "seed": 7}
        response = await client.post("/sim/replay", json=request)
        print("Replay response:", response.status_code, response.text)
        assert response.status_code == 200, "Expected HTTP 200 for the saved trace"
        body = response.json()
        assert body["ok"] is True and body["id"] == "IDENTICAL"

        after = await read_state(client)
        print("After replay:", after)
        assert after["state"] == "STOPPED" and after["time"] == 80
        assert after["seed"] == 7 and after["positions"]["P1"] == 5
        print("PASS: HTTP replay reported IDENTICAL and restored the AT-01 final state.")


if __name__ == "__main__":
    asyncio.run(run())
