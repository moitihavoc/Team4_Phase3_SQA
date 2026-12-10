"""F-67 probe: does a door obstruction reach the operator as an alert? Owner: Cuong, WS-D.

SRS 7.5 table, row "Door obstruction" (written before the run): "Re-open and generate alert
event". So an obstruction at t=13.5 s, while the AT-01 doors close at floor 27, must (a) reopen
the doors and (b) put one alert in front of the operator.
From the repo root:

    python qa/probes/mutation/probe_obstruction_alert.py
"""

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import scenarios  # noqa: E402
from app.modules import module_set  # noqa: E402
from contracts.enums import FaultKind, ServiceEventType  # noqa: E402
from contracts.messages import Alert, FaultInjected, ServiceEvent  # noqa: E402
from simulation.engine import Engine  # noqa: E402


def run(kind: FaultKind) -> None:
    base = scenarios.get("AT-01")
    fault = FaultInjected(t_sim=13.5, car_id="P1", kind=kind)
    engine = Engine(
        module_set("real", "real", "real")[0],
        dataclasses.replace(base, inputs=(*base.inputs, fault)),
    )
    engine.run_to_end()
    reopened = engine.bus.select(ServiceEvent, event=ServiceEventType.DOOR_REOPENED)
    print(f"{kind.value} injected on P1 at t=13.5 s")
    print(f"    DOOR_REOPENED events at : {[e.t_sim for e in reopened]}")
    print(f"    Alert messages          : {[a.kind.value for a in engine.bus.select(Alert)]}")
    print(f"    alerts shown to operator: {[a['kind'] for a in engine.snapshot()['alerts']]}")


if __name__ == "__main__":
    run(FaultKind.OBSTRUCTION)
    run(FaultKind.DOOR_LOCK_LOSS)  # for comparison: this one does raise an alert
