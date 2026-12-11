"""The mutation list for D-1 (constants) and D-3 (guards). Owner: Cuong, WS-D.

Every entry changes ONE thing in Team 3's code at b05f50b. ``srs`` is what the SRS (or the
DECISIONS row) fixes, written down before the run: a suite that verifies it must go red.

Group C: one constant in contracts/config.py (plan task D-1).
Group G: one guard or rule in cabin/, dispatch/, control_center/ or simulation/ (task D-3:
"could this test fail if the behaviour were wrong?").
Group T: the same question for tests whose name claims more than their body checks.

No mutation adds or removes a line, because tests/engine/test_demo.py compares recorded line
numbers with the source and would fail for a reason that has nothing to do with the change.
"""

from dataclasses import dataclass

CONFIG = "contracts/config.py"
CABIN = "cabin/cabin.py"
PROPOSAL = "cabin/proposal.py"
DISPATCH = "dispatch/controller.py"
PLANNING = "dispatch/planning.py"
MISSIONS = "dispatch/missions.py"
CENTER = "control_center/center.py"
PERMISSIONS = "control_center/permissions.py"


@dataclass(frozen=True)
class Mutation:
    id: str
    file: str
    old: str  # must occur exactly once
    new: str
    req: str
    srs: str


def const(number: int, name: str, old: str, new: str, req: str, srs: str) -> Mutation:
    return Mutation(f"C{number:02d}", CONFIG, f"\n{name} = {old}", f"\n{name} = {new}", req, srs)


CONSTANTS = [
    const(0, "FLOORS", "40", "40", "-", "CONTROL RUN: nothing changed, the suite must be green"),
    const(1, "FLOORS", "40", "41", "SYS-01, CC-03", "40 floors"),
    const(2, "MIN_FLOOR", "1", "2", "SYS-01, SYS-03", "floors start at 1"),
    const(3, "MAX_FLOOR", "40", "41", "SYS-01, SYS-03", "floors end at 40"),
    const(4, "SECONDS_PER_FLOOR", "2.0", "2.5", "2.4, eq. (1)", "2 s per floor"),
    const(5, "DWELL_S", "6.0", "7.0", "2.4, eq. (2)", "6 s dwell at each served stop"),
    const(6, "DOOR_OPENING_S", "1.0", "2.0", "D-03", "1 + 4 + 1 = 6 s door cycle"),
    const(7, "DOOR_OPEN_S", "4.0", "3.0", "DOOR-03, D-03", "1 + 4 + 1 = 6 s door cycle"),
    const(8, "INSERT_CUTOFF_FLOORS", "1.0", "0.5", "MOVE-06", "one-floor insertion cutoff"),
    const(9, "INSERT_CUTOFF_FLOORS", "1.0", "1.5", "MOVE-06", "one-floor insertion cutoff"),
    const(10, "FULL_LOAD_KG", "900.0", "950.0", "CB-02, SEN-03", "FULL_LOAD = 900 kg"),
    const(11, "FULL_LOAD_KG", "900.0", "850.0", "CB-02, SEN-03", "FULL_LOAD = 900 kg"),
    const(12, "MAX_LOAD_KG", "1000.0", "1050.0", "CB-02, SEN-03", "MAX_LOAD = 1000 kg"),
    const(13, "MAX_LOAD_KG", "1000.0", "950.0", "CB-02, SEN-03", "MAX_LOAD = 1000 kg"),
    const(14, "DEFAULT_PASSENGER_KG", "75.0", "80.0", "D-07", "75 kg per passenger"),
    const(15, "DEFAULT_R", "3", "4", "DC-03", "R = 3 floors"),
    const(16, "DEFAULT_W", "5", "6", "DC-03", "W = 5 s"),
    const(17, "DELAY_CAP_S", "10.0", "11.0", "DC-04, NFR-02", "DELAY_CAP = 10 s"),
    const(18, "DELAY_CAP_S", "10.0", "9.0", "DC-04, NFR-02", "DELAY_CAP = 10 s"),
    const(19, "AGE_LIMIT_S", "60.0", "600.0", "DC-06, NFR-03", "AGE_LIMIT = 60 s"),
    const(20, "AGE_LIMIT_S", "60.0", "0.0", "DC-06, NFR-03", "AGE_LIMIT = 60 s"),
    const(21, "ACK_TIMEOUT_S", "2.0", "3.0", "REQ-04, D-10", "proposal expires after 2 s"),
    const(22, "ACK_TIMEOUT_S", "2.0", "20.0", "REQ-04, D-10", "proposal expires after 2 s"),
    const(23, "TELEMETRY_HEARTBEAT_S", "1.0", "2.0", "SEN-01, D-11", "heartbeat every 1 s"),
    const(24, "TELEMETRY_STALE_S", "3.0", "4.0", "DC-02, D-11", "stale after 3 s"),
    const(25, "TELEMETRY_STALE_S", "3.0", "30.0", "DC-02, D-11", "stale after 3 s"),
    const(26, "DEFAULT_DELIVERY_DELAY_S", "0.0", "0.1", "D-06", "no delivery delay"),
    const(
        27,
        "MEDICAL_CAPABLE",
        'frozenset({"P1", "P2", "P3", "P4"})',
        'frozenset({"P1", "P2", "P3"})',
        "MED-01, D-20",
        "P1-P4 may serve MEDICAL",
    ),
    const(
        28,
        "MEDICAL_CAPABLE",
        'frozenset({"P1", "P2", "P3", "P4"})',
        'frozenset({"P1", "P2", "P3", "P4", "G1"})',
        "MED-01, D-20",
        "G1 may not serve MEDICAL",
    ),
    const(
        29,
        "FREIGHT_CAPABLE",
        'frozenset({"G1", "P1", "P2", "P3", "P4"})',
        'frozenset({"G1", "P1"})',
        "FRT-01, D-21",
        "any configured P-car may carry freight",
    ),
    const(30, "FREIGHT_FIRST_CHOICE", '"G1"', '"P1"', "4.5, D-21", "G1 is tried first"),
    const(31, "FREIGHT_MAX_KG", "MAX_LOAD_KG", "2000.0", "FRT-01, D-54", "rated payload 1000 kg"),
    const(32, "LAMBDA", "0.5", "1.0", "OPT-04, D-32", "lambda = 0.5"),
    const(33, "MU_S", "100.0", "10.0", "OPT-04, D-32", "mu = 100 s"),
    const(34, "R_DOMAIN", "(1, 2, 3, 4, 5)", "(1, 2, 3, 4)", "OPT-02, D-33", "R in 1..5"),
    const(
        35,
        "HOLDOUT_SEEDS",
        "(101, 102, 103, 104, 105)",
        "(1, 2, 3, 4, 5)",
        "OPT-05, D-34",
        "held-out traces are separate from the training traces 1-5",
    ),
    const(36, "DRAIN_S", "300.0", "30.0", "NFR-04, D-31", "300 s drain before counting unserved"),
    const(37, "SATSA_MAX_EVALS", "30", "55", "OPT-03, D-35", "at most 30 evaluations per run"),
    const(
        38, "TRAFFIC_MEAN_INTERVAL_S", "12.0", "20.0", "OPT-04, D-64", "one passenger every 12 s"
    ),
    const(39, "WEAR_MONTH_S", "30 * 24 * 3600.0", "24 * 3600.0", "Wear NFR, D-76", "30-day month"),
    const(40, "WEAR_RESET_MONTHS", "6", "12", "Wear NFR, D-76", "reset every 6 months"),
    const(41, "WEAR_MONTH_LIMIT", "0.05", "0.10", "Wear NFR, D-76", "5 % at every month end"),
    const(42, "WEAR_PENALTY_S_PER_FLOOR", "0.2", "0.1", "Wear NFR, D-78", "0.2 s per floor"),
    const(43, "WEAR_MAX_PENALTY_S", "8.0", "30.0", "Wear NFR, D-78", "penalty at most 8 s"),
]


def guard(number: int, file: str, old: str, new: str, req: str, srs: str) -> Mutation:
    return Mutation(f"G{number:02d}", file, old, new, req, srs)


GUARDS = [
    # --- Cabin: permission to move (SAF-01, MOVE-02, CB-02) ------------------------------
    guard(
        1,
        CABIN,
        "            self.hold != CabinMode.FAULT_HOLD\n            and self._locked()",
        "            True\n            and self._locked()",
        "EMG-02, SAF-01",
        "no motion in FAULT_HOLD",
    ),
    guard(
        2,
        CABIN,
        "            and self._locked()\n            and self._sensors_valid()",
        "            and True\n            and self._sensors_valid()",
        "SAF-01, MOVE-02",
        "motion only with doors confirmed locked",
    ),
    guard(
        3,
        CABIN,
        "            and self._sensors_valid()\n            and self.load_kg",
        "            and True\n            and self.load_kg",
        "MOVE-02, SEN-02",
        "motion only with valid position and load readings",
    ),
    guard(
        4,
        CABIN,
        "            and self.load_kg <= MAX_LOAD_KG\n",
        "            and True\n",
        "CB-02, SEN-03",
        "refuse to initiate motion above MAX_LOAD",
    ),
    guard(
        5,
        CABIN,
        "            and not (self.faults & STOPPING_FAULTS)\n        )",
        "            and True\n        )",
        "MOVE-02, SAF-01",
        "no motion with a motion-inhibiting fault",
    ),
    guard(
        6,
        CABIN,
        "if not self._at_landing() or self.hold == CabinMode.FAULT_HOLD:\n                return",
        "if not self._at_landing():\n                return",
        "DOOR-05, EMG-02",
        "no normal door opening during FAULT_HOLD",
    ),
    guard(
        7,
        CABIN,
        "if not self._at_landing() or self.hold == CabinMode.FAULT_HOLD:\n                return",
        "if self.hold == CabinMode.FAULT_HOLD:\n                return",
        "DOOR-02, SAF-02",
        "doors open only stationary in the landing door zone",
    ),
    guard(
        8,
        CABIN,
        "return self.load_kg > MAX_LOAD_KG or self.phase in WAITING_FOR_CONFIRMATION",
        "return self.phase in WAITING_FOR_CONFIRMATION",
        "CB-05",
        "on overload, hold doors and motion",
    ),
    guard(
        9,
        CABIN,
        "if FaultKind.MOTION_SERIOUS not in self.faults and not (self.faults & STOPPING_FAULTS):",
        "if FaultKind.MOTION_SERIOUS not in self.faults:",
        "EMG-04",
        "return to AUTO only after ALL readiness checks pass",
    ),
    guard(
        10,
        CABIN,
        "if not self._at_landing() or self.onboard or self._pending_dests():",
        "if not self._at_landing() or self._pending_dests():",
        "SEN-05",
        "handoff needs onboard passenger count equal to zero",
    ),
    guard(
        11,
        CABIN,
        "        if not self._sensors_valid():\n            return\n        self._event(",
        "        if False:\n            return\n        self._event(",
        "SEN-02, SEN-05",
        "a bad position / door-zone reading is no proof of a safe handoff",
    ),
    guard(
        12,
        CABIN,
        "            if self.load_kg > MAX_LOAD_KG:\n                # FRT-03",
        "            if False:\n                # FRT-03",
        "FRT-03",
        "the Cabin load check must pass before the direct leg",
    ),
    # --- Cabin: proposal validation (CB-01) ----------------------------------------------
    guard(
        13,
        PROPOSAL,
        "    if msg.expected_route_version != state.version:",
        "    if msg.expected_route_version > state.version:",
        "CB-01, SIM-06",
        "a stale route version is NACKed",
    ),
    guard(
        14,
        PROPOSAL,
        "    if FaultKind.POSITION_SENSOR in state.faults:",
        "    if False:",
        "CB-01, SEN-02",
        "NACK with an invalid position (reason POSITION_INVALID)",
    ),
    guard(
        15,
        PROPOSAL,
        "    if FaultKind.DOOR_LOCK_LOSS in state.faults:",
        "    if False:",
        "CB-01",
        "a route is accepted only if the door/lock state is valid",
    ),
    guard(
        16,
        PROPOSAL,
        "    if state.mission_id is not None and msg.mission_id != state.mission_id:",
        "    if False:",
        "MED-05, FRT-03",
        "no other work during an exclusive mission leg",
    ),
    guard(
        17,
        PROPOSAL,
        "    if new_pickups and state.load_kg >= FULL_LOAD_KG:",
        "    if new_pickups and state.load_kg > FULL_LOAD_KG:",
        "CB-02, SEN-03",
        "at exactly 900 kg new ordinary pickups are already bypassed",
    ),
    guard(
        18,
        PROPOSAL,
        "    if not state.pending_dests <= proposed_dests:",
        "    if False:",
        "CB-03",
        "accepted onboard destinations stay committed",
    ),
    # --- Dispatch (DC, REQ, MED, SAF-04) -------------------------------------------------
    guard(
        19,
        DISPATCH,
        "key=lambda c: (now - c.created_at < AGE_LIMIT_S, c.created_at, c.request_id),",
        "key=lambda c: (c.created_at, c.request_id),",
        "DC-06",
        "a call aged >= 60 s is evaluated ahead of ordinary new work",
    ),
    guard(
        20,
        DISPATCH,
        "key=lambda c: (now - c.created_at < AGE_LIMIT_S, c.created_at, c.request_id),",
        "key=lambda c: (now - c.created_at >= AGE_LIMIT_S, c.created_at, c.request_id),",
        "DC-06",
        "a call aged >= 60 s goes first (here it goes LAST)",
    ),
    guard(
        21,
        DISPATCH,
        "        for stop, eta in estimates.items():\n"
        "            references.setdefault(stop, eta)\n"
        "        current_stops",
        "        for stop, eta in estimates.items():\n"
        "            references[stop] = eta\n"
        "        current_stops",
        "DC-04",
        "reference ETAs are fixed at commitment, never reset",
    ),
    guard(
        22,
        PLANNING,
        "        if any(etas[stop] - references.get(stop, baseline[stop]) > DELAY_CAP_S"
        " for stop in stops):",
        "        if False:",
        "DC-04, NFR-02",
        "reject an insertion that adds more than 10 s",
    ),
    guard(
        23,
        DISPATCH,
        "            key=lambda item: item.approval.mission_type != MissionType.MEDICAL,",
        "            key=lambda item: item.approval.mission_type == MissionType.MEDICAL,",
        "MED-01, 5.5",
        "MEDICAL comes before new freight work",
    ),
    guard(
        24,
        DISPATCH,
        "            if msg.committed_version != command.proposal.expected_route_version + 1:",
        "            if False:",
        "REQ-03",
        "confirm only after the Cabin ACKs the accepted route version",
    ),
    guard(
        25,
        DISPATCH,
        "        command.state = CommandState.RECONCILING\n        out.extend(",
        "        self._reject(command, suppress=False)\n        out.extend(",
        "SAF-04, REQ-04",
        "on a missing ACK hold the reservation until reconciliation",
    ),
    guard(
        26,
        DISPATCH,
        "        if self._fire:\n            return",
        "        if False:\n            return",
        "7.6, D-24",
        "fire input suspends ordinary planning",
    ),
    guard(
        27,
        DISPATCH,
        "                if call.rejected.get(car_id) == car_fingerprint(telemetry):",
        "                if False:",
        "REQ-04",
        "after a NACK try the next eligible car, not the same one again",
    ),
    guard(
        28,
        MISSIONS,
        "    if telemetry is None or now - telemetry.t_sim > TELEMETRY_STALE_S:",
        "    if telemetry is None:",
        "MED-01",
        "stale cars are excluded from missions",
    ),
    guard(
        29,
        MISSIONS,
        "    if car_id not in capable or car_id not in approval.allowed_cars:",
        "    if car_id not in approval.allowed_cars:",
        "MED-01",
        "incompatible cars are excluded",
    ),
    guard(
        30,
        DISPATCH,
        "                if not self._usable(car_id) or car_id in busy:",
        "                if not self._usable(car_id):",
        "MED-05, FRT-03",
        "a car reserved for a mission gets no ordinary work",
    ),
    # --- Control Center (CC-01, CC-04, SEC 5.3) ------------------------------------------
    guard(
        31,
        PERMISSIONS,
        "RECOVERY_ROLES: frozenset[Role] = frozenset({Role.SUPERVISOR})",
        "RECOVERY_ROLES: frozenset[Role] = frozenset({Role.SUPERVISOR, Role.MAINTAINER})",
        "CC-04, EMG-04",
        "only a supervisor authorizes the return to AUTO",
    ),
    guard(
        32,
        CENTER,
        "        elif mode not in RECOVERABLE_MODES:",
        "        elif False:",
        "CC-04",
        "recovery applies to a held car only",
    ),
    # --- Simulation engine ---------------------------------------------------------------
    guard(
        33,
        "simulation/bus.py",
        "(deliver_at, int(priority_of(msg)), self._seq, msg)",
        "(deliver_at, 0, self._seq, msg)",
        "SIM-04",
        "same-time events are ordered by fixed priority category",
    ),
    # G02, G03 and G05 each remove one of three checks that overlap (STOPPING_FAULTS already
    # holds the sensor faults and DOOR_LOCK_LOSS). G34 removes all three at once.
    Mutation(
        "G34",
        "cabin/cabin.py",
        """            and self._locked()
            and self._sensors_valid()
            and self.load_kg <= MAX_LOAD_KG
            and not (self.faults & STOPPING_FAULTS)
""",
        """            and True
            and True
            and self.load_kg <= MAX_LOAD_KG
            and True
""",
        "SAF-01, MOVE-02, SEN-02",
        "no motion while unlocked or with an invalid sensor (all three overlapping checks)",
    ),
]


def narrow(number: int, file: str, old: str, new: str, req: str, srs: str) -> Mutation:
    return Mutation(f"T{number:02d}", file, old, new, req, srs)


# Group T: added after reading the tests. Each breaks the words of a requirement whose named
# test looked narrower than its name.
NARROW_TESTS = [
    narrow(
        1,
        "optimization/report.py",
        'put({"type": "run", "inputs": asdict(inputs), "summary": summary})',
        'put({"type": "run", "inputs": {}, "summary": {}})',
        "NFR-06, LOG-04",
        "runs record optimizer seeds, objective parameters and scenario IDs",
    ),
    narrow(
        2,
        "optimization/report.py",
        '"objective": e.objective,\n                    "rejected": e.rejected,',
        '"objective": None,\n                    "rejected": (),',
        "NFR-06, LOG-04",
        "runs record fitness values and invalid candidates",
    ),
    narrow(
        3,
        "web/app.js",
        'lit.set(`${c.floor}:${c.direction}`, owned ? "owned" : "pending");',
        'lit.set(`${c.floor}:${c.direction}`, "owned");',
        "UI-02",
        "the hall panel distinguishes a pending call from an assigned call",
    ),
    narrow(
        4,
        "web/app.js",
        'if (c.status === "SERVED") continue;\n    const owned',
        'if (c.status === "ASSIGNED") continue;\n    const owned',
        "UI-02",
        "the indicator goes out only after verified service",
    ),
    narrow(
        5,
        "simulation/metrics.py",
        '"p95_wait": nearest_rank(waits, 0.95),',
        '"p95_wait": nearest_rank(waits, 0.50),',
        "LOG-03, NFR-03",
        "record the P95 Hall Call pickup wait",
    ),
    narrow(
        6,
        "simulation/metrics.py",
        '"max_wait": waits[-1] if waits else None,',
        '"max_wait": waits[0] if waits else None,',
        "NFR-03",
        "measure the maximum observed pickup wait",
    ),
    narrow(
        7,
        "optimization/metrics.py",
        'medical.append(entry["t_sim"] - t0)',
        'medical.append(entry["t_sim"] + t0 + 999.0)',
        "LOG-03",
        "record the medical pickup time",
    ),
    narrow(
        8,
        "optimization/metrics.py",
        'freight.append(entry["t_sim"] - t0)',
        'freight.append(entry["t_sim"] + t0 + 999.0)',
        "LOG-03",
        "record the freight mission completion time",
    ),
    narrow(
        9,
        CABIN,
        "door_zone=not self.moving and motion.is_landing(pos),",
        "door_zone=True,",
        "SEN-01, DOOR-02",
        "publish the door-zone reading",
    ),
    narrow(
        10,
        DISPATCH,
        "rank = (eta, len(telemetry.stops), CAR_ORDER.index(car_id))",
        "rank = (eta, 0, CAR_ORDER.index(car_id))",
        "DC-05, D-13",
        "equal ETAs: the car with fewest committed stops, then car ID",
    ),
    narrow(
        11,
        DISPATCH,
        "rank = (eta, len(telemetry.stops), CAR_ORDER.index(car_id))",
        "rank = (0.0, len(telemetry.stops), CAR_ORDER.index(car_id))",
        "DC-05",
        "prefer the earliest feasible pickup ETA",
    ),
    narrow(
        12,
        "simulation/metrics.py",
        "if reference is not None and eta - reference > DELAY_CAP_S + TOLERANCE_S:",
        "if False:",
        "OPT-04, D-63",
        "a route beyond the cumulative DELAY_CAP invalidates the run",
    ),
    Mutation(
        "T13",
        "app/modules.py",
        'return importlib.import_module(FAKE[kind]), "fake", f"fake ({real_name}/ not found)"',
        'raise RuntimeError("no fallback")',
        "D-60",
        "auto uses the fake when the real package is missing, and says so",
    ),
]

ALL = CONSTANTS + GUARDS + NARROW_TESTS
