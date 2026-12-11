"""C-3: check replay of a complete JSON record from another application."""

import asyncio
import json
from pathlib import Path

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR, read_state

TRACE = Path("qa/evidence/C3-foreign-replay.jsonl")


async def run() -> None:
    record = json.loads(TRACE.read_text(encoding="ascii"))
    assert record == {"application": "inventory-demo", "event": "item_received", "quantity": 2}

    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-03", seed=3)
    transport = httpx.ASGITransport(app=create_app(runner), raise_app_exceptions=False)

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        before = await read_state(client)
        print("Before replay:", before)
        assert before["state"] == "PAUSED" and before["time"] == 0 and before["seed"] == 3
        assert set(before["positions"]) == {"P1", "P2", "P3", "P4", "G1"}

        request = {**OPERATOR, "trace": TRACE.as_posix(), "seed": 7}
        response = await client.post("/sim/replay", json=request)
        print("Replay response:", response.status_code, response.text)

        after = await read_state(client)
        print("After replay:", after)
        assert after == before, "Session fields changed after replay of the foreign trace"

        if response.is_success:
            assert response.json().get("ok") is False, "API accepted the foreign trace"
        else:
            assert response.is_client_error, "Expected a handled refusal"

        print("PASS: foreign trace refused; observed session fields stayed unchanged.")


if __name__ == "__main__":
    asyncio.run(run())
