"""C-3: check a valid passenger hall call after AT-01 has stopped."""

import asyncio

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from qa.probes.lifecycle.reset_twice import OPERATOR


async def run() -> None:
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-01", seed=0)
    transport = httpx.ASGITransport(app=create_app(runner))

    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        start = await client.post("/sim/start", json=OPERATOR)
        start.raise_for_status()
        assert start.json()["ok"] is True
        runner.tick(80.0)

        response = await client.get("/snapshot")
        response.raise_for_status()
        before = response.json()
        print("Before hall call:", before["sim_state"], before["t_sim"], "calls:", before["calls"])
        assert before["sim_state"] == "STOPPED" and before["t_sim"] == 80

        request = {"role": "PASSENGER", "floor": 10, "direction": "UP"}
        result = await client.post("/hall-call", json=request)
        print("Hall call request:", request)
        print("Hall call response:", result.status_code, result.text)

        response = await client.get("/snapshot")
        response.raise_for_status()
        after = response.json()
        print("After hall call:", after["sim_state"], after["t_sim"], "calls:", after["calls"])

        assert result.status_code == 409, "Expected HTTP 409 for the stopped session"
        body = result.json()
        assert body["ok"] is False and body["reason"] == "INVALID_STATE"
        assert after["sim_state"] == "STOPPED" and after["t_sim"] == 80
        assert after["calls"] == before["calls"], "Hall-call list changed after refusal"
        print("PASS: valid hall call refused with INVALID_STATE; clock and calls unchanged.")


if __name__ == "__main__":
    asyncio.run(run())
