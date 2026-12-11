"""F-01 probe: a door-open request is honoured while the position/door-zone sensor is faulted.

Expected (SRS DOOR-02, SAF-02, SEN-02, 7.5 table): doors open only when the door-zone
sensor identifies the served landing; an invalid position/door-zone reading must block
or defer the operation, never be treated as safe.

Run from the repo root:  python qa/probes/conformance/f01_door_opens_without_valid_door_zone.py
"""

from _common import events, run

from contracts.enums import FaultKind
from contracts.messages import CabinInit, DoorRequest, FaultInjected
from simulation.scenario import Scenario

for kind in (FaultKind.POSITION_SENSOR, FaultKind.SENSOR_CONFLICT):
    scenario = Scenario(
        name=f"F01-{kind.value}",
        fleet=(CabinInit(car_id="P1", floor=10),),
        duration_s=20.0,
        inputs=(
            FaultInjected(t_sim=1.0, car_id="P1", kind=kind),
            DoorRequest(t_sim=2.0, car_id="P1", open=True),
        ),
    )
    engine = run(scenario)
    door = [
        (e["t_sim"], e["event"])
        for e in events(engine, "ServiceEvent", car="P1")
        if str(e["event"]).startswith("DOOR")
    ]
    tel = [e for e in events(engine, "CabinTelemetry", car="P1") if e["t_sim"] >= 2.0]
    states = sorted({(e["door"], e["sensors_valid"]) for e in tel})
    zone = sorted({str(e.get("door_zone")) for e in tel})
    print(f"fault={kind.value}: door events {door}")
    print(f"   telemetry (door, sensors_valid) after the request: {states}; door_zone={zone}")
    opened = any(d != "CLOSED" for d, valid in states if not valid)
    print(f"   VERDICT: {'DOOR OPENED WITH INVALID SENSORS' if opened else 'door stayed closed'}")
