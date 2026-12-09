"""Shared runner for WS-B scenario probes. Not a probe itself.

Every probe builds a Scenario, calls run(), and prints a timeline of what happened, the
metrics and the log sha256. The full event log goes to qa/evidence/<ID>-log.jsonl.
The run is deterministic: a checker re-runs the same probe and must get the same sha256.
(--replay cannot be used: it only knows Team 3's registered scenarios.)
"""

import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("REPO_ROOT", Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(ROOT))

from app.modules import module_set  # noqa: E402
from contracts.messages import (  # noqa: E402
    Alert,
    HallCallAck,
    MissionStatusUpdate,
    RouteReply,
    ServiceEvent,
)
from simulation.engine import Engine  # noqa: E402

EVIDENCE = Path(os.environ.get("EVIDENCE_DIR", ROOT / "qa" / "evidence"))


def describe(msg) -> str | None:
    """One line for the messages that matter to a behaviour check; None to skip."""
    t = f"{msg.t_sim:8.1f}"
    if isinstance(msg, HallCallAck):
        ok = "accepted" if msg.accepted else f"REJECTED {msg.reason}"
        dup = " duplicate" if msg.duplicate else ""
        return f"{t}  hall {msg.floor}/{msg.direction} {ok}{dup} id={msg.request_id}"
    if isinstance(msg, ServiceEvent):
        extra = msg.ref_id or msg.passenger_id or ""
        reason = f" ({msg.reason})" if msg.reason else ""
        return f"{t}  {msg.car_id:<3} {msg.event:<20} floor {msg.floor:<3} {extra}{reason}"
    if isinstance(msg, RouteReply) and not msg.accepted:
        return f"{t}  {msg.car_id:<3} NACK {msg.command_id} {msg.reason}"
    if isinstance(msg, MissionStatusUpdate):
        car = f" car {msg.car_id}" if msg.car_id else ""
        reason = f" ({msg.reason})" if msg.reason else ""
        return f"{t}  {msg.mission_id} {msg.status}{car}{reason}"
    if isinstance(msg, Alert):
        return f"{t}  ALERT {msg.kind} car={msg.car_id} {msg.details}"
    return None


def run(probe_id: str, scenario, until: float | None = None, verbose: bool = False) -> Engine:
    """Run the scenario with the real modules and print the timeline. Returns the engine."""
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    modules, _ = module_set("auto", "auto", "auto")
    log = EVIDENCE / f"{probe_id}-log.jsonl"
    engine = Engine(modules, scenario, 0, log)
    engine.start()
    engine.advance_to(until if until is not None else engine.end_t)
    report(probe_id, engine, verbose)
    return engine


def report(probe_id: str, engine: Engine, verbose: bool = False) -> None:
    print(f"== {probe_id}: {engine.scenario.description}")
    for msg in engine.bus.delivered:
        line = describe(msg)
        if line and (verbose or "DOOR_OPENING" not in line and "CAR_DEPARTED" not in line):
            print(line)
    m = engine.metrics()
    print("metrics:", ", ".join(f"{k}={v if v is None else round(v, 2)}" for k, v in m.items()))
    print(f"state {engine.state} at t={engine.now:g}; log sha256 {engine.log_sha256()}")
    print(f"event log: {EVIDENCE / (probe_id + '-log.jsonl')}")
