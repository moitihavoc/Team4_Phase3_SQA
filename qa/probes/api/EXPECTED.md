# WS-C1 — expected results, written before the probes were run

Owner: Phuc. System under review pinned to `b05f50b`. Every expectation below comes from the SRS
(`docs/SRS-Group2-v1.1.pdf`) or from a claim Team 3 makes in its own code or `DECISIONS.md`. It
was written down before any probe in this folder was executed; the probes print *expected* next
to *actual* so a deviation is visible without interpretation.

## Requirements this stream is checked against

| Source | What it says (paraphrased) |
|---|---|
| SRS 2.3 | Medical Coordinator: *submit an authenticated medical transport mission*. Passenger: UP/DOWN, destination, alarm; no special mode approval. Operator / Supervisor: approve missions, acknowledge faults, authorize return to service. Maintainer: record maintenance and fault corrections. |
| SRS 4.3 CC-01 | Check role, requested floors and mission type before accepting medical or material requests. Rejected grants shall not change Cabin route state. |
| SRS 4.3 CC-03 | Approve a mission only when origin, destination and compatible capabilities are specified. |
| SRS 4.3 CC-04, 7.6 EMG-04 | A supervisor-mediated recovery step before a faulted cabin returns to AUTO. |
| SRS 4.5 FRT-01 | *Authenticate* staff and validate material declaration, floors, rated payload and cabin capability before choosing a car. |
| SRS 5.3 | Only authorized medical and building roles may submit privileged missions; a supervisor approves return from maintenance / fault hold. Control Center logs approvals, refusals, emergency alerts and route-version decisions with timestamps. |
| SRS 7.1 table | MEDICAL and FREIGHT require a *valid, recorded* role authorization. |
| SRS 7.9 | Sensitive mission attributes shall be role-limited. |
| SRS App. B | "Security implementation: role-gated missions and traceable operator decisions — *select app authentication mechanism*" (left open for team sign-off). |
| SRS 4.1 DC-01 | Validate floors 1–40; forbid DOWN on 1 and UP on 40. |
| SRS 7.5 | Invalid sensor readings must block or defer an operation; *they must never be silently turned into a safe value*. Load / overload: block departure above MAX_LOAD. |
| SRS 7.5 SEN-03, 4.2 CB-02 | Refuse to initiate motion when modeled load exceeds MAX_LOAD = 1000 kg. |
| SRS 7.7 | Passenger input (Hall Call, Cabin Destination): validate and store as a single canonical event. |
| DECISIONS D-23 | Role chosen in the UI; backend checks the role on every privileged command; no passwords. |
| DECISIONS D-53 | MEDICAL request: MEDICAL_COORDINATOR only. FREIGHT: BUILDING_STAFF only. Recovery and policy decision: SUPERVISOR. Alert ack: OPERATOR or SUPERVISOR. |
| DECISIONS D-54 | FREIGHT needs non-empty material, a weight, weight ≤ 1000 kg; floors 1..40 and different. |
| `api/app.py` docstring | 403 wrong role, *nothing reaches the simulation*; 422 malformed body. |
| `api/commands.py` docstring | Non-finite numbers are refused because they "would poison module state and make the snapshot invalid JSON"; a floor sent as "abc" must never reach a module. |

## C-1 Roles and access control — expected

For every POST endpoint in `contracts.ui.COMMANDS` that has a role list:

1. **No role** → refused (403 `UNAUTHORIZED_ROLE`), nothing reaches the simulation (D-53, app docstring).
2. **Unknown role** (`"ADMIN"`) → refused (422 or 403), nothing reaches the simulation.
3. **A role the endpoint does not allow** → 403 `UNAUTHORIZED_ROLE`, recorded in `/audit` (SRS 5.3: refusals logged with timestamps).
4. **An allowed role** → accepted.
5. **A MEDICAL mission requested by BUILDING_STAFF** (an allowed role at the API for `/mission`, wrong for the type) → rejected by Control Center with `UNAUTHORIZED_ROLE`, no route change (CC-01, D-53), and the refusal logged (5.3).
6. **Authentication** (2.3, FRT-01, 7.1): a privileged mission is only granted to a requester whose role has been *authenticated*. Expected per SRS: a client that merely writes `"role": "MEDICAL_COORDINATOR"` in the body cannot obtain a MEDICAL mission. Team 3's documented position (D-23, App. B open item): no authentication by design. Severity is to be set against App. B, not inflated.
7. **Sensitive mission attributes** (7.9): mission details (material, weight, origin/destination of a MEDICAL mission) are not served to a caller without a privileged role.

## C-2 Malformed input — expected

For every POST endpoint:

| Input | Expected |
|---|---|
| Empty body / not an object / invalid JSON | 422, nothing reaches the simulation |
| Wrong JSON type for a plain field (string floor, int for bool, bool for int, float for int) | 422 |
| Unknown enum value (direction, kind, action, mission_type) | 422 |
| Missing required field | 422 |
| Extra unknown fields, including the base fields `msg_id`, `t_sim`, `deliver_at` | ignored; they must not change the message's identity or time |
| Duplicate keys (`role` twice) | one consistent interpretation used by the role check and the message |
| Floors outside 1..40 on `/hall-call` | 409 `FLOOR_OUT_OF_RANGE` (DC-01) |
| Floors outside 1..40 on `/destination` | rejected with a reason (DC-01, 7.7 "validate") |
| Unknown `car_id` (`"P9"`, `""`, a 10 kB string) on any car command | refused with a reason; the simulation keeps running |
| `weight_kg` ≤ 0 or absurdly large on `/passenger/board`, `/mission/confirm` | refused: an invalid load reading must block or defer the operation, never silently become a safe value (7.5); the cabin must never move with modeled load > 1000 kg (SEN-03, CB-02) |
| Very large finite numbers (1e308) summed into module state | never produce `inf` in module state or a snapshot that is not valid JSON (their `api/commands.py` claim) |
| Very long strings (`passenger_id`, `material`, `run_id`) | bounded, or at least they do not break the snapshot / stream |
| Very deep nesting | 422 "nested too deeply" (their claim) |
| `/sim/replay` `trace` | a trace the operator provides; it must not let a caller make the server open arbitrary paths or hang |
| `/sim/speed` `factor` 0, negative, huge | clamped to 0.1..50 (their `MIN_SPEED`, `MAX_SPEED`) |
| `/sim/reset` `seed` huge / negative; unknown scenario | accepted or refused with a reason; never a 500 |
