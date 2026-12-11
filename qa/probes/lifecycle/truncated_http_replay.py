"""C-3: check how HTTP replay handles an incomplete local AT-01 trace."""

import asyncio
from pathlib import Path

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR, read_state

TRACE = Path("qa/evidence/C3-truncated-replay-trace.jsonl")


async def run() -> None:
    assert TRACE.is_file(), f"Missing test trace: {TRACE}"

    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-03", seed=3)
    transport = httpx.ASGITransport(app=create_app(runner), raise_app_exceptions=False)

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        before = await read_state(client)
        print("Before replay:", before)
        assert before["state"] == "PAUSED" and before["time"] == 0 and before["seed"] == 3

        request = {**OPERATOR, "trace": TRACE.as_posix(), "seed": 7}
        response = await client.post("/sim/replay", json=request)
        print("Replay response:", response.status_code, response.text)

        after = await read_state(client)
        print("After replay:", after)
        assert after == before, "Session state, clock, seed or cabin positions changed"

        if 200 <= response.status_code < 300:
            assert response.json().get("ok") is False, "API accepted the incomplete trace"
        else:
            assert 400 <= response.status_code < 500, "Expected a handled client error"

        print("PASS: replay reported failure and the observed session fields stayed unchanged.")


if __name__ == "__main__":
    asyncio.run(run())
