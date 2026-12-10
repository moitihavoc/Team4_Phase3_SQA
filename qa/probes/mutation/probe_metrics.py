"""F-62 probe: are the LOG-03 / NFR-03 numbers right, although no test checks them?

Owner: Cuong, WS-D. Mutations T05-T08 corrupt P95, maximum wait, medical pickup time and freight
completion time, and all tests still pass. This probe recomputes the numbers from the delivered
messages with our own code and compares them with Team 3's. Expected (written before the run):
  wait = HALL_CALL_SERVED minus the time the call was accepted (LOG-03, D-30); P95 by nearest
  rank: the ceil(0.95 n)-th smallest; medical pickup = MISSION_PICKUP_DONE minus approval; freight
  completion = COMPLETED minus approval.
From the repo root:

    python qa/probes/mutation/probe_metrics.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import scenarios  # noqa: E402
from app.modules import module_set  # noqa: E402
from contracts.enums import MissionStatus, ServiceEventType  # noqa: E402
from contracts.messages import (  # noqa: E402
    HallCallAck,
    MissionApproval,
    MissionStatusUpdate,
    ServiceEvent,
)
from optimization.metrics import measure  # noqa: E402
from simulation.engine import Engine  # noqa: E402


def play(name: str) -> Engine:
    engine = Engine(module_set("real", "real", "real")[0], scenarios.get(name))
    engine.run_to_end()
    return engine


def our_waits(engine: Engine) -> list[float]:
    accepted = {
        a.request_id: a.t_sim
        for a in engine.bus.select(HallCallAck)
        if a.accepted and not a.duplicate
    }
    served: dict[str, float] = {}
    for event in engine.bus.select(ServiceEvent, event=ServiceEventType.HALL_CALL_SERVED):
        served.setdefault(event.ref_id, event.t_sim)
    return sorted(served[c] - accepted[c] for c in served)


def main() -> None:
    same = True
    for name in ("TRAIN-1", "TRAIN-2", "HOLDOUT-101"):
        engine = play(name)
        waits = our_waits(engine)
        rank = -(-95 * len(waits) // 100)  # ceil(0.95 n) in whole numbers
        ours = (round(waits[rank - 1], 3), round(waits[-1], 3))
        m = measure(engine, 0, "COMMITMENT")
        theirs = (round(m.p95_wait, 3), round(m.max_wait, 3))
        same &= ours == theirs
        print(f"{name}: {len(waits)} calls served; (P95, max) ours {ours}, theirs {theirs}")
    for name, field, done in (
        ("AT-03", "medical_pickup_s", ServiceEventType.MISSION_PICKUP_DONE),
        ("AT-04", "freight_completion_s", MissionStatus.COMPLETED),
    ):
        engine = play(name)
        (approval,) = engine.bus.select(MissionApproval)
        if isinstance(done, ServiceEventType):
            end = engine.bus.select(ServiceEvent, event=done)[0].t_sim
        else:
            end = engine.bus.select(MissionStatusUpdate, status=done)[0].t_sim
        ours, theirs = (end - approval.t_sim,), getattr(measure(engine, 0, "COMMITMENT"), field)
        same &= ours == theirs
        print(f"{name}: {field} ours {ours}, theirs {theirs}")
    print("RESULT:", "the code is right, only the tests are missing" if same else "DIFFERENT")


if __name__ == "__main__":
    main()
