"""F-42: the role is a string the client writes into the body; any client gets any privilege.

Run from the repo root:
    python qa/probes/api/f42_self_declared_role.py

One client, no credentials, sends three privileged requests by writing a role string:
a MEDICAL mission (MEDICAL_COORDINATOR), a serious fault cleared and recovered to AUTO
(OPERATOR, MAINTAINER, SUPERVISOR), and a building-wide fire recall (OPERATOR).

Expected (SRS 2.3 "submit an *authenticated* medical transport mission"; 4.5 FRT-01
"*Authenticate* staff"; 7.1 table "MEDICAL and FREIGHT require a valid, recorded role
authorization"; CC-04 / EMG-04 supervisor-mediated recovery; 5.3 only authorized roles):
privileged requests need an authenticated identity. Team 3's position: D-23 "no passwords",
README "real authentication ... deferred by design"; SRS App. B leaves the mechanism open.
"""

from _harness import advance, header, make
from role_claims import check_a_claimed_coordinator, check_c_recovery_by_anyone


def check_fire_recall() -> None:
    print("## Fire recall from the same anonymous client")
    print("expected: only an authenticated operator can suspend ordinary service")
    spy, client = make()
    res = client.post("/fire", json={"role": "OPERATOR", "active": True})
    advance(spy, 1)
    call = client.post("/hall-call", json={"floor": 12, "direction": "UP"})
    advance(spy, 20)
    calls = spy.runner.snapshot()["calls"]
    print(f"actual: /fire -> HTTP {res.status_code}; then a hall call -> HTTP {call.status_code}")
    print(f"        calls 20 s later: {[(c['floor'], c['status'], c['owner']) for c in calls]}")
    print(f"        alerts: {[a['kind'] for a in spy.runner.snapshot()['alerts']]}")
    print()


def main() -> None:
    header("F-42 any client can claim any role")
    check_a_claimed_coordinator()
    check_c_recovery_by_anyone()
    check_fire_recall()


if __name__ == "__main__":
    main()
