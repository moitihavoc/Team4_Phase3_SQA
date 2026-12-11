"""WS-C1 / C-1: what a caller gets by *claiming* a role. One anonymous client, no credentials.

Run from the repo root:
    python qa/probes/api/role_claims.py

Expected (qa/probes/api/EXPECTED.md, C-1 items 5-7):
  A  SRS 2.3, 4.5 FRT-01, 7.1 table: a MEDICAL mission needs an *authenticated* coordinator /
     a "valid, recorded role authorization". A client that only writes the role string into
     the body is not authenticated.
  B  CC-01, D-53: MEDICAL requested by BUILDING_STAFF is rejected UNAUTHORIZED_ROLE.
  C  CC-04, EMG-04, 5.3: return from FAULT_HOLD needs a *supervisor*-mediated recovery.
  D  PROJECT_PLAN.md "REST commands" table: /door may be called by the "passenger in that car".
  E  SRS 7.9: sensitive mission attributes shall be role-limited.
"""

from _harness import advance, car, events, header, make

MEDICAL = {"mission_type": "MEDICAL", "origin": 2, "destination": 30}


def check_a_claimed_coordinator() -> None:
    print("## A  MEDICAL mission from a client that only *claims* MEDICAL_COORDINATOR")
    print("expected (2.3, FRT-01, 7.1): refused or challenged - no authenticated identity exists")
    spy, client = make()
    res = client.post("/mission", json={"role": "MEDICAL_COORDINATOR", **MEDICAL})
    advance(spy, 5)
    missions = spy.runner.snapshot()["missions"]
    print(f"actual: HTTP {res.status_code} {res.json()}")
    for m in missions:
        print(
            f"        mission {m['mission_id']} {m['mission_type']} status={m['status']} "
            f"car={m['car_id']}"
        )
    print("        credential checked: none (the role is the string in the request body)")
    print()


def check_b_wrong_type_for_role() -> None:
    print("## B  BUILDING_STAFF asks for a MEDICAL mission")
    print("     (BUILDING_STAFF may call /mission, but not for this mission type)")
    print("expected (CC-01, D-53): rejected UNAUTHORIZED_ROLE; refusal recorded (5.3)")
    spy, client = make()
    res = client.post("/mission", json={"role": "BUILDING_STAFF", **MEDICAL})
    advance(spy, 5)
    missions = spy.runner.snapshot()["missions"]
    audit = client.get("/audit").json()
    print(f"actual: HTTP {res.status_code} {res.json()}")
    for m in missions:
        print(f"        mission {m['mission_id']} status={m['status']} reason={m['reason']}")
    on_mission = [a for a in audit if a["command"] == "/mission"]
    print(f"        GET /audit entries for /mission: {on_mission}")
    print()


def check_c_recovery_by_anyone() -> None:
    print("## C  Serious fault, cleared and recovered to AUTO by the same anonymous client")
    print("expected (CC-04, EMG-04): only a supervisor can authorize the return to AUTO")
    spy, client = make()
    advance(spy, 1)
    client.post("/fault", json={"role": "OPERATOR", "car_id": "P3", "kind": "MOTION_SERIOUS"})
    advance(spy, 2)
    held = car(spy, "P3")["mode"]
    client.post(
        "/fault/clear", json={"role": "MAINTAINER", "car_id": "P3", "kind": "MOTION_SERIOUS"}
    )
    advance(spy, 2)
    res = client.post("/recovery", json={"role": "SUPERVISOR", "car_id": "P3"})
    advance(spy, 5)
    print(f"actual: P3 mode after the fault: {held}")
    print(f"        /recovery claiming SUPERVISOR: HTTP {res.status_code} {res.json()}")
    print(f"        P3 mode after recovery: {car(spy, 'P3')['mode']}")
    print("        three roles (OPERATOR, MAINTAINER, SUPERVISOR) claimed by one client")
    print()


def check_d_door_passenger_in_that_car() -> None:
    print("## D  /door on a car with nobody in it")
    print("expected (PROJECT_PLAN REST table: 'passenger in that car'): refused - P2 is empty")
    spy, client = make()
    advance(spy, 1)
    before = car(spy, "P2")
    res = client.post("/door", json={"role": "PASSENGER", "car_id": "P2", "open": True})
    advance(spy, 3)
    after = car(spy, "P2")
    opened = [e for e in events(spy, "ServiceEvent") if e.get("car_id") == "P2"]
    print(f"actual: P2 passengers={before['passengers']} door before={before['door']}")
    print(f"        /door: HTTP {res.status_code} {res.json()}")
    print(
        f"        P2 door 3 s later={after['door']}; P2 service events: "
        f"{[(e['t_sim'], e['event']) for e in opened]}"
    )
    print()
    print("## D2 Impact: a remote 'passenger' keeps P1's doors open at floor 27 (AT-01)")
    print("expected: AT-01 oracle - P1 leaves floor 27 at 14 s, destination 5 served at 58.0 s")
    print("          (AT-01 ends at t=80 s)")
    for hold in (False, True):
        spy, client = make()
        left_27 = None
        for t in range(0, 80):
            if hold and 10 <= t <= 70 and t % 3 == 0:
                client.post("/door", json={"role": "PASSENGER", "car_id": "P1", "open": True})
            advance(spy, 1)
            if left_27 is None and t > 9 and car(spy, "P1")["position"] < 27:
                left_27 = spy.runner.engine.now
        served = [
            e["t_sim"]
            for e in events(spy, "ServiceEvent")
            if e.get("event") == "DEST_SERVED" and e.get("car_id") == "P1"
        ]
        label = "/door open=true every 3 s, t=10..70" if hold else "no extra requests          "
        print(
            f"actual: {label}: P1 below floor 27 first seen at t={left_27}; "
            f"DEST_SERVED at {served or 'not before the scenario ends (80 s)'}"
        )
    print()


def check_e_sensitive_attributes() -> None:
    print("## E  Mission attributes visible without any role")
    print("expected (7.9): sensitive mission attributes role-limited")
    spy, client = make()
    client.post(
        "/mission",
        json={
            "role": "BUILDING_STAFF",
            "mission_type": "FREIGHT",
            "origin": 3,
            "destination": 25,
            "material": "CONTROLLED-DRUGS-CRATE-7",
            "weight_kg": 300.0,
        },
    )
    client.post("/mission", json={"role": "MEDICAL_COORDINATOR", **MEDICAL})
    advance(spy, 3)
    snap = client.get("/snapshot").json()  # no role, no header, nothing
    with client.websocket_connect("/ws") as ws:
        pushed = ws.receive_json()
    print("actual: GET /snapshot (no role):")
    for m in snap["missions"]:
        print(
            f"        {m['mission_id']} {m['mission_type']} {m['origin']}->{m['destination']} "
            f"car={m['car_id']} status={m['status']}"
        )
    leaked = [line for line in snap["last_events"] if "CONTROLLED-DRUGS" in line]
    print(f"        last_events lines naming the material: {len(leaked)}")
    for line in leaked[:2]:
        print(f"          {line[:150]}")
    ws_leak = any("CONTROLLED-DRUGS" in line for line in pushed["last_events"])
    print(f"        WS /ws first push (no role) contains the material: {ws_leak}")
    print()


def main() -> None:
    header("C-1 role claims: what an unauthenticated client can do")
    check_a_claimed_coordinator()
    check_b_wrong_type_for_role()
    check_c_recovery_by_anyone()
    check_d_door_passenger_in_that_car()
    check_e_sensitive_attributes()


if __name__ == "__main__":
    main()
