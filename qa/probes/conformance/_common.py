"""Shared helpers for the WS-A conformance probes (Felix). Not a probe itself.

The probes in this folder were written with Claude Code (Claude Opus 5.5); each docstring quotes the
SRS expectation it checks. See the Derivation field of the matching finding.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.modules import module_set  # noqa: E402
from simulation.engine import Engine  # noqa: E402

REAL, _ = module_set()


def run(scenario) -> Engine:
    engine = Engine(REAL, scenario)
    engine.run_to_end()
    return engine


def events(engine: Engine, *types: str, car: str | None = None) -> list[dict]:
    """ServiceEvents (and other log entries) in time order, optionally filtered."""
    out = []
    for e in engine.bus.log:
        if types and e.get("msg_type") not in types and e.get("event") not in types:
            continue
        if car is not None and e.get("car_id") != car:
            continue
        out.append(e)
    return out
