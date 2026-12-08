"""WS-C2 / C-2: at least one malformed request to every POST endpoint, plus targeted checks.

Run from the repo root:
    python qa/probes/api/malformed_input.py

Expected (qa/probes/api/EXPECTED.md, C-2 table): a malformed body is refused with 422 (or the
role check's 403) and *nothing reaches the simulation*. The targeted checks print expected and
actual side by side; the confirmed deviations have their own scripts (f40_..f45_ in this folder).
"""

from _harness import Spy, advance, header, make
from role_matrix import BODIES, allowed_roles

from contracts.enums import Role


def role_for(path: str) -> dict:
    roles = allowed_roles(path)
    return {} if roles is None else {"role": sorted(roles)[0].value}


def wrong_type(body: dict) -> dict:
    """The first field flipped to a JSON type it does not accept."""
    key, value = next(iter(body.items()))
    if isinstance(value, bool):
        return {**body, key: 1}  # int for a bool
    if isinstance(value, (int, float)):
        return {**body, key: "abc"}
    return {**body, key: ["a", "list"]}


def missing_field(body: dict) -> dict | None:
    if not body:
        return None
    key = next(iter(body))
    return {k: v for k, v in body.items() if k != key}


ENUM_FIELDS = {"direction", "kind", "action", "mission_type"}

RAW_CASES: list[tuple[str, bytes]] = [
    ("empty body", b""),
    ("JSON array", b"[1, 2]"),
    ("invalid JSON", b"{floor: 3"),
    ("NaN literal", b'{"floor": NaN, "direction": "UP", "weight_kg": NaN, "factor": NaN}'),
    ("1e400 (inf)", b'{"floor": 1e400, "weight_kg": 1e400, "factor": 1e400}'),
]


def sweep() -> int:
    print("## Sweep: every POST endpoint")
    print(f"{'endpoint':18} {'case':16} {'HTTP':>4} {'reached':7} detail")
    bad = 0
    for path, body in BODIES.items():
        role = role_for(path)
        cases: list[tuple[str, dict | bytes]] = [(n, raw) for n, raw in RAW_CASES]
        if body:  # /sim/start and /sim/pause take no fields: nothing to give a wrong type
            cases.append(("wrong type", {**role, **wrong_type(body)}))
        dropped = missing_field(body)
        if dropped is not None:
            cases.append(("missing field", {**role, **dropped}))
        enum_key = next((k for k in body if k in ENUM_FIELDS), None)
        if enum_key:
            cases.append(("unknown enum", {**role, **body, enum_key: "SIDEWAYS"}))
        for name, sent in cases:
            spy, client = make()
            if isinstance(sent, bytes):
                res = client.post(path, content=sent, headers={"content-type": "application/json"})
            else:
                res = client.post(path, json=sent)
            data = res.json()
            reached = spy.reached() > 0
            refused = res.status_code in (403, 422) and not reached
            # 409 + reason: the simulation itself refused it, with a reason (acceptable).
            refused |= res.status_code == 409 and bool(data.get("reason"))
            # An empty body is a valid request for /sim/start and /sim/pause (no arguments), and
            # "missing field" on /sim/reset just keeps the current scenario: not deviations.
            harmless = path in ("/sim/start", "/sim/pause") and name == "empty body"
            harmless |= path == "/sim/reset" and name == "missing field"
            ok = refused or harmless
            bad += not ok
            detail = str(data.get("detail") or data.get("reason") or "")[:48]
            mark = "" if ok else "   <-- accepted"
            if path == "/optimization/run" and name == "missing field" and not ok:
                mark += " (no 'method': the runner defaults to SATSA and starts a run)"
            print(
                f"{path:18} {name:16} {res.status_code:>4} {'yes' if reached else 'no':7} "
                f"{detail}{mark}"
            )
    print(f"\nmalformed requests that reached the simulation (unexpected): {bad}\n")
    return bad


def targeted() -> None:
    print("## Targeted checks")
    spy, client = make()
    advance(spy, 5)
    client.post(
        "/hall-call",
        json={
            "floor": 12,
            "direction": "UP",
            "t_sim": -999,
            "msg_id": "MSG-000001",
            "deliver_at": 99999,
        },
    )
    msg = spy.submitted[-1]
    print(
        "base fields in the body    expected: ignored | actual: "
        f"msg_id={msg.msg_id!r} t_sim={msg.t_sim} deliver_at={msg.deliver_at}"
    )

    raw = b'{"role": "PASSENGER", "car_id": "P2", "open": true, "role": "OPERATOR"}'
    res = client.post("/door", content=raw, headers={"content-type": "application/json"})
    print(
        "duplicate 'role' keys      expected: one consistent reading | actual: "
        f"HTTP {res.status_code} {res.json()['reason']} (last key wins for check and message)"
    )

    for depth in (5_000, 100_000):
        raw = ('{"floor": ' + "[" * depth + "]" * depth + ', "direction": "UP"}').encode()
        res = client.post("/hall-call", content=raw)
        print(
            f"nesting depth {depth:<7}      expected: 422 | actual: HTTP {res.status_code} "
            f"{res.json().get('detail')}"
        )

    for factor in (0, -10, 1e300):
        client.post("/sim/speed", json={"role": "OPERATOR", "factor": factor})
        print(
            f"/sim/speed factor {factor:<8} expected: clamped to 0.1..50 | actual: "
            f"speed={spy.runner.speed}"
        )

    for body in ({"seed": 10**200}, {"seed": -5}, {"scenario": "NOPE"}, {"seed": 1.5}):
        res = client.post("/sim/reset", json={"role": Role.OPERATOR.value, **body})
        print(
            f"/sim/reset {str(body)[:24]:24} expected: ok or a reason, never 500 | actual: "
            f"HTTP {res.status_code} {res.json().get('reason') or res.json().get('detail')}"
        )

    big = "x" * (20 * 1024 * 1024)
    spy, client = make()
    res = client.post(
        "/passenger/board",
        json={"role": "OPERATOR", "car_id": "P2", "passenger_id": big, "weight_kg": 70.0},
    )
    print(
        f"20 MB passenger_id         expected: bounded | actual: HTTP {res.status_code}, "
        "no size limit on body or strings"
    )
    print()


def main() -> None:
    header("C-2 malformed input: every POST endpoint")
    sweep()
    targeted()


if __name__ == "__main__":
    _ = Spy  # re-exported for readers of this file
    main()
