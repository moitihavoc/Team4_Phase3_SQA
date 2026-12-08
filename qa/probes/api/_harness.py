"""Shared set-up for the WS-C1 API probes (Phuc). Not a probe itself.

Runs Team 3's real FastAPI app (``api.create_app``) in-process on their real ``SimRunner``
with the real Dispatch, Cabin and Control Center modules. No server, no wall clock: the probe
advances simulated time itself with ``engine.advance_to``, so every run is deterministic and
needs nothing but ``python qa/probes/api/<probe>.py`` from the repo root.

``Spy`` wraps the runner and records what the API hands to the simulation, so a probe can
show whether a refused request really "never reaches the simulation" (api/app.py docstring).
"""

import json
import platform
import subprocess
import sys
import warnings
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

warnings.simplefilter("ignore")  # library deprecation notices are not findings

from fastapi.testclient import TestClient  # noqa: E402

from api import create_app  # noqa: E402
from app.modules import module_set  # noqa: E402
from app.runner import SimRunner  # noqa: E402
from contracts.messages import Message  # noqa: E402
from contracts.runtime import SimCommand  # noqa: E402
from contracts.ui import CommandResult  # noqa: E402


class Spy:
    """SimControl that records every submit / control call, then delegates to the runner."""

    def __init__(self, runner: SimRunner) -> None:
        self.runner = runner
        self.submitted: list[Message] = []
        self.controls: list[tuple[SimCommand, dict[str, Any]]] = []

    def submit(self, msg: Message) -> CommandResult:
        self.submitted.append(msg)
        return self.runner.submit(msg)

    def control(self, command: SimCommand, **args: Any) -> CommandResult:
        self.controls.append((command, args))
        return self.runner.control(command, **args)

    def snapshot(self):
        return self.runner.snapshot()

    def subscribe(self, callback):
        return self.runner.subscribe(callback)

    def scenarios(self) -> list[str]:
        return self.runner.scenarios()

    def reached(self) -> int:
        return len(self.submitted) + len(self.controls)


def make(scenario: str = "AT-01", seed: int = 0, start: bool = True) -> tuple[Spy, TestClient]:
    """Real modules, real runner, real API. The simulation is RUNNING at t=0 if ``start``."""
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario=scenario, seed=seed)
    if start:
        runner.engine.start()
    spy = Spy(runner)
    return spy, TestClient(create_app(spy, web_dir=None))


def advance(spy: Spy, seconds: float) -> None:
    engine = spy.runner.engine
    engine.advance_to(engine.now + seconds)


def car(spy: Spy, car_id: str) -> dict[str, Any]:
    return next(c for c in spy.runner.snapshot()["cars"] if c["car_id"] == car_id)


def events(spy: Spy, *types: str) -> list[dict[str, Any]]:
    """Log entries whose ``msg_type`` or ``event`` is one of ``types`` (all if none)."""
    out = []
    for line in spy.runner.engine.bus.log:
        entry = line if isinstance(line, dict) else json.loads(line)
        if not types or entry.get("msg_type") in types or entry.get("event") in types:
            out.append(entry)
    return out


def header(title: str) -> None:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True
        ).stdout.strip()
    except OSError:
        commit = "?"
    print(f"# {title}")
    print(
        f"# repo HEAD {commit} (system under review pinned to b05f50b) | "
        f"Python {platform.python_version()} | {platform.system()} {platform.release()}"
    )
    print()
