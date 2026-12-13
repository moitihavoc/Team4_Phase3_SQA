"""F-03 probe: a car leaves MAINTENANCE for AUTO without any readiness check.

Expected (SRS EMG-04, CC-04, AC-010-3): "A supervisor shall authorize return from
FAULT_HOLD or MAINTENANCE to AUTO only after the simulation indicates all specified
readiness checks have passed." Team 3's own D-09 / MaintenanceSet docstring: on=False
records the work as done; return to AUTO "still needs RecoveryApproved".

Run 1: maintenance on, never recorded as done, supervisor asks for recovery.
Run 2: as run 1, but P1 also has an active POSITION_SENSOR fault.
Run 3 (control): the same fault under FAULT_HOLD instead of MAINTENANCE.

Run from the repo root:  python qa/probes/conformance/f03_maintenance_exit_skips_readiness.py
"""

from _common import events, run

from contracts.enums import CabinMode, FaultKind, Role
from contracts.messages import (
    CabinInit,
    FaultCleared,
    FaultInjected,
    MaintenanceSet,
    RecoveryRequest,
)
from simulation.scenario import Scenario


def modes(engine) -> list[tuple[float, str]]:
    seen, out = None, []
    for e in events(engine, "CabinTelemetry", car="P1"):
        if e["mode"] != seen:
            seen = e["mode"]
            out.append((e["t_sim"], seen))
    return out


runs = {
    "1 maintenance, work never recorded done": (
        MaintenanceSet(t_sim=1.0, car_id="P1", on=True, role=Role.MAINTAINER),
        RecoveryRequest(t_sim=5.0, car_id="P1", role=Role.SUPERVISOR),
    ),
    "2 maintenance + active POSITION_SENSOR fault": (
        MaintenanceSet(t_sim=1.0, car_id="P1", on=True, role=Role.MAINTAINER),
        FaultInjected(t_sim=2.0, car_id="P1", kind=FaultKind.POSITION_SENSOR),
        RecoveryRequest(t_sim=5.0, car_id="P1", role=Role.SUPERVISOR),
    ),
    "3 control: FAULT_HOLD + active POSITION_SENSOR fault": (
        FaultInjected(t_sim=1.0, car_id="P1", kind=FaultKind.MOTION_SERIOUS),
        FaultCleared(t_sim=1.5, car_id="P1", kind=FaultKind.MOTION_SERIOUS),
        FaultInjected(t_sim=2.0, car_id="P1", kind=FaultKind.POSITION_SENSOR),
        RecoveryRequest(t_sim=5.0, car_id="P1", role=Role.SUPERVISOR),
    ),
}
for label, inputs in runs.items():
    engine = run(
        Scenario(name="F03", fleet=(CabinInit(car_id="P1", floor=10),), duration_s=12.0,
                 inputs=inputs)
    )
    final = engine.snapshot()["cars"][0]
    print(f"Run {label}:")
    print(f"   mode timeline {modes(engine)}")
    print(f"   at t=12: mode={final['mode']} faults={final['faults']}")
    back = final["mode"] == CabinMode.AUTO.value
    print(f"   VERDICT: {'RETURNED TO AUTO' if back else 'still held'}")
