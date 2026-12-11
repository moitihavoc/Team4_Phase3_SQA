"""F-04 probe: privileged missions are accepted from any caller that *claims* a role.

Expected (SRS FRT-01 "Authenticate staff ...", 2.3 "Submit an authenticated medical
transport mission", 5.3 "Only authorized medical and building roles may submit
privileged missions", 7.1 "MEDICAL and FREIGHT require a valid, recorded role
authorization"): the system establishes who the caller is before it accepts a
privileged mission. The mechanism is left open (Appendix B), authentication is not.

The probe uses one anonymous HTTP client (no cookie, header, token or password) against
the real API + SimRunner + real modules and only changes the "role" string in the body.

Run from the repo root:  python qa/probes/conformance/f04_privileged_roles_are_self_declared.py
"""

from _common import REAL
from fastapi.testclient import TestClient

from api import create_app
from app.runner import SimRunner

runner = SimRunner(REAL, scenario="DEMO", seed=0)
client = TestClient(create_app(runner, web_dir=None))
medical = {"mission_type": "MEDICAL", "origin": 2, "destination": 30}
freight = {"mission_type": "FREIGHT", "origin": 1, "destination": 30,
           "material": "steel", "weight_kg": 400}
cases = [
    ("/mission", {"role": "PASSENGER", **medical}),
    ("/mission", {"role": "MEDICAL_COORDINATOR", **medical}),
    ("/mission", {"role": "BUILDING_STAFF", **freight}),
    ("/fault", {"role": "OPERATOR", "car_id": "P2", "kind": "MOTION_SERIOUS"}),
    ("/recovery", {"role": "SUPERVISOR", "car_id": "P2"}),
]
print(f"request headers sent: {dict(client.headers)}")
for path, body in cases:
    r = client.post(path, json=body)
    print(f"POST {path:10} role={body['role']:20} -> {r.status_code} {r.json()}")
print("GET /audit ->", client.get("/audit").json())
