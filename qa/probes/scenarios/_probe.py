"""Shared runner for WS-B scenario probes. Not a probe itself.

Every probe builds a Scenario, calls run(), and prints a timeline of what happened, the
end state from engine.snapshot() (cars, calls, missions, alerts), the metrics and the
log sha256. The end state matters: alerts raised by Control Center itself (ALARM, FIRE,
UNAVAILABLE) and call states such as PENDING exist only in the snapshot, never on the bus
(Team 3's O-9), so a timeline alone can make a correct run look wrong.
The full event log goes to qa/evidence/<ID>-log.jsonl.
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
    print_end_state(engine.snapshot())
    m = engine.metrics()
    print("metrics:", ", ".join(f"{k}={v if v is None else round(v, 2)}" for k, v in m.items()))
    print(f"state {engine.state} at t={engine.now:g}; log sha256 {engine.log_sha256()}")
    print(f"event log: {EVIDENCE / (probe_id + '-log.jsonl')}")


def print_end_state(snap: dict) -> None:
    """Print what the snapshot holds at the end of the run: every car, every hall call,
    any destination not SERVED, every mission and every alert."""
    print(f"-- end state at t={snap['t_sim']:g}")
    for c in snap["cars"]:
        faults = ",".join(c["faults"]) or "-"
        mission = c["mission_id"] or "-"
        print(
            f"car   {c['car_id']:<3} floor {c['floor_display']:<3} {c['mode']:<17}"
            f" door {c['door']:<8} load {c['load_kg']:g}kg faults {faults}"
            f" mission {mission} stops {c['stops']}"
        )
    for call in snap["calls"]:
        print(
            f"call  {call['request_id']} {call['floor']}/{call['direction']} {call['status']}"
            f" owner {call['owner']} created {call['created_at']:g}"
        )
    for d in snap["dests"]:
        if d["status"] != "SERVED":
            print(f"dest  {d['passenger_id']} car {d['car_id']} floor {d['floor']} {d['status']}")
    for m in snap["missions"]:
        reason = f" ({m['reason']})" if m["reason"] else ""
        print(
            f"miss  {m['mission_id']} {m['mission_type']} {m['origin']}->{m['destination']}"
            f" {m['status']} car {m['car_id']}{reason}"
        )
    for a in snap["alerts"]:
        ack = " acked" if a["acknowledged"] else ""
        print(f"alert {a['kind']} car={a['car_id']} {a['details']} t={a['t_sim']:g}{ack}")
