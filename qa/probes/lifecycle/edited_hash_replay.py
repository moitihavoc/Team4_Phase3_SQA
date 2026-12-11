"""C-3: check D-59 replay comparison with one edited footer hash."""

import asyncio
from pathlib import Path

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR

TRACE = Path("qa/evidence/C3-edited-hash-replay-trace.jsonl")


async def run() -> None:
    assert TRACE.is_file(), f"Missing edited trace: {TRACE}"

    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-03", seed=3)
    transport = httpx.ASGITransport(app=create_app(runner))

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        request = {**OPERATOR, "trace": TRACE.as_posix(), "seed": 7}
        response = await client.post("/sim/replay", json=request)
        print("Trace:", TRACE)
        print("Replay response:", response.status_code, response.text)
        assert response.json().get("id") == "DIFFERENT", "Expected DIFFERENT for the edited hash"
        print("PASS: replay detected the one-character footer hash change.")


if __name__ == "__main__":
    asyncio.run(run())
