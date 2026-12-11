"""WS-C1 / C-1: every POST endpoint x {no role, unknown role, disallowed role, allowed role}.

Run from the repo root:
    python qa/probes/api/role_matrix.py

Expected (qa/probes/api/EXPECTED.md, C-1 items 1-4; D-53; api/app.py docstring): with no role,
an unknown role or a disallowed role the request is refused and *nothing reaches the
simulation*; with an allowed role it passes the role check. A refused (403) request appears in
GET /audit (SRS 5.3). Each row prints the HTTP status, the reason and whether anything was
handed to the simulation (Spy.reached), then PASS / DEVIATION against that expectation.
"""

from _harness import header, make

from contracts.enums import Role
from contracts.ui import COMMANDS

SPEED = "/sim/speed"

# A minimal well-formed body for each endpoint. Engine commands that would start real work
# get an argument the simulation refuses (409), which still proves the role check passed.
BODIES: dict[str, dict] = {
    "/hall-call": {"floor": 10, "direction": "UP"},
    "/destination": {"car_id": "P2", "floor": 10, "passenger_id": "PAX-X"},
    "/passenger/board": {"car_id": "P2", "passenger_id": "PAX-X", "weight_kg": 75.0},
    "/passenger/exit": {"car_id": "P2", "passenger_id": "PAX-X"},
    "/door": {"car_id": "P2", "open": True},
    "/alarm": {"car_id": "P2"},
    "/mission": {"mission_type": "MEDICAL", "origin": 2, "destination": 30},
    "/mission/confirm": {
        "mission_id": "MIS-0001",
        "car_id": "P1",
        "action": "LOADED",
        "weight_kg": 80.0,
    },
    "/fault": {"car_id": "P3", "kind": "OBSTRUCTION"},
    "/fault/clear": {"car_id": "P3", "kind": "OBSTRUCTION"},
    "/fire": {"active": False},
    "/maintenance": {"car_id": "P4", "on": False},
    "/recovery": {"car_id": "P4"},
    "/alert/ack": {"alert_id": "ALR-0001"},
    "/policy/approve": {"run_id": "RUN-0001", "approve": False},
    "/sim/start": {},
    "/sim/pause": {},
    "/sim/reset": {"scenario": "AT-01"},
    "/sim/replay": {"trace": "qa/evidence/does-not-exist.jsonl"},
    "/optimization/run": {"method": "NO-SUCH-METHOD"},
    SPEED: {"factor": 1.0},
}


def allowed_roles(path: str) -> frozenset[Role] | None:
    if path == SPEED:  # api/app.py: same roles as /sim/start
        path = "/sim/start"
    return next(c.roles for c in COMMANDS if c.path == path)


def cases(path: str) -> list[tuple[str, str | None, bool]]:
    """(label, role sent, should pass the role check)."""
    roles = allowed_roles(path)
    if roles is None:  # open to anyone: only an unknown role should be refused
        return [
            ("no role", None, True),
            ("unknown ADMIN", "ADMIN", False),
            ("any role (PASSENGER)", Role.PASSENGER.value, True),
        ]
    wrong = next(r for r in Role if r not in roles)
    right = sorted(roles)[0]
    return [
        ("no role", None, False),
        ("unknown ADMIN", "ADMIN", False),
        (f"wrong {wrong.value}", wrong.value, False),
        (f"allowed {right.value}", right.value, True),
    ]


def main() -> None:
    header("C-1 role matrix: every POST endpoint")
    print(f"{'endpoint':18} {'case':28} {'HTTP':>4} {'reason/detail':34} reached  verdict")
    deviations = 0
    for path, body in BODIES.items():
        for label, role, should_pass in cases(path):
            spy, client = make()  # fresh system per request: no cross-talk between rows
            sent = dict(body)
            if role is not None:
                sent["role"] = role
            res = client.post(path, json=sent)
            data = res.json()
            reason = data.get("reason") or data.get("detail") or ""
            reached = spy.reached() > 0
            passed_check = res.status_code != 403 and not (
                res.status_code == 422 and "role" in reason
            )
            refused_ok = not should_pass and not reached and not passed_check
            allowed_ok = should_pass and passed_check
            audited = ""
            if res.status_code == 403:
                audit = client.get("/audit").json()
                audited = " audit:yes" if any(e["command"] == path for e in audit) else " audit:NO"
                if audited == " audit:NO":
                    refused_ok = False
            ok = refused_ok or allowed_ok
            deviations += not ok
            print(
                f"{path:18} {label:28} {res.status_code:>4} {str(reason)[:34]:34} "
                f"{'yes' if reached else 'no':7}  {'PASS' if ok else 'DEVIATION'}{audited}"
            )
    print()
    print(f"deviations from the expected role behaviour: {deviations}")


if __name__ == "__main__":
    main()
