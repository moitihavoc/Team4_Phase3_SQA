"""Check the documented refusal of a second optimization request during an active run."""

import asyncio
from threading import Event

import httpx

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner, default_optimizer


async def active_runs(client):
    response = await client.get("/snapshot")
    response.raise_for_status()
    runs = response.json()["optimization"]["runs"]
    return [(entry["run_id"], entry["status"]) for entry in runs]


async def run() -> None:
    release = Event()

    def controlled_optimizer(method, quick, progress):
        if not release.wait(timeout=30):
            raise TimeoutError("Probe timed out before releasing the optimizer")
        return default_optimizer(method, quick, progress)

    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, optimizer=controlled_optimizer)
    transport = httpx.ASGITransport(app=create_app(runner))
    request = {"role": "OPERATOR", "method": "GRID", "quick": True}

    try:
        async with httpx.AsyncClient(transport=transport, base_url="http://sim.test") as client:
            first = await client.post("/optimization/run", json=request)
            print("First response:", first.status_code, first.text)
            assert first.status_code == 200 and first.json()["ok"] is True
            run_id = first.json()["id"]
            assert isinstance(run_id, str) and run_id

            before = await active_runs(client)
            print("Runs before second request:", before)
            assert before == [(run_id, "RUNNING")], "First run must still be active"

            second = await client.post("/optimization/run", json=request)
            print("Second response:", second.status_code, second.text)

            after = await active_runs(client)
            print("Runs after second request:", after)
            assert second.status_code == 409, "Expected HTTP 409"
            body = second.json()
            assert body["ok"] is False and body["reason"] == "INVALID_STATE"
            assert after == before, "Expected only the original RUNNING entry"
    finally:
        release.set()
        runner.wait_for_optimizations()

    print("PASS: second request refused; only the original run was registered.")


if __name__ == "__main__":
    asyncio.run(run())
