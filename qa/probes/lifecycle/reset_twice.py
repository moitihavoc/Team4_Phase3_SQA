"""From the repo root: python -m qa.probes.lifecycle.reset_twice."""

import asyncio
import json

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner

AT01_POSITIONS = {"P1": 31, "P2": 1, "P3": 1, "P4": 1, "G1": 1}
OPERATOR = {"role": "OPERATOR"}


async def read_state(client: httpx.AsyncClient) -> dict:
    response = await client.get("/snapshot")
    response.raise_for_status()
    snapshot = response.json()
    positions = {car["car_id"]: car["position"] for car in snapshot["cars"]}
    assert len(positions) == len(snapshot["cars"]), "duplicate car IDs in snapshot"
    return {
        "state": snapshot["sim_state"],
        "time": snapshot["t_sim"],
        "seed": snapshot["seed"],
        "positions": positions,
    }


async def run() -> None:
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-03", seed=3)
    transport = httpx.ASGITransport(app=create_app(runner))
    async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
        start = await client.post("/sim/start", json=OPERATOR)
        start.raise_for_status()
        assert start.json()["ok"] is True
        runner.tick(1.0)
        before = await read_state(client)
        print("Before reset:", json.dumps(before, sort_keys=True))
        assert before["state"] == "RUNNING" and before["time"] == 1.0
        assert before["seed"] == 3 and before["positions"] != AT01_POSITIONS

        for attempt in (1, 2):
            response = await client.post(
                "/sim/reset", json={**OPERATOR, "scenario": "AT-01", "seed": 7}
            )
            print(f"Reset {attempt}: HTTP {response.status_code} {response.text}")
            assert response.status_code == 200 and response.json()["ok"] is True
            observed = await read_state(client)
            print(f"Snapshot {attempt}:", json.dumps(observed, sort_keys=True))
            assert observed["positions"] == AT01_POSITIONS, "unexpected fleet after reset"
            assert observed["seed"] == 7 and observed["time"] == 0, "unexpected seed or clock"
    print("PASS: both resets restored the declared AT-01 positions, seed and initial clock.")


if __name__ == "__main__":
    asyncio.run(run())
