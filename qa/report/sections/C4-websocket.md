# C-4 — WebSocket client isolation (Nhan)

At product revision `b05f50b`, Team 3 states that a slow WebSocket client falls behind only itself (`api/app.py:14`). Each connection has its own sender, and the feed retains the newest waiting snapshot (`api/stream.py`).

Nhan ran the probe on Windows using two in-process ASGI connections to the product WebSocket route and a real AT-01 runner with seed 7. The probe held one connection's send callback open to control when that connection could receive its next frame. All times below are simulated seconds. [Expected results](../../probes/stream/C4-client-isolation-expected.md)

| Case | Observed result | Verdict |
|---|---|---|
| Client stops reading | With the slow connection's 1 s send blocked, the fast connection received snapshots at 1, 2 and 3 s. | Pass |
| Clients consume at different speeds | After release, the slow connection received its in-flight 1 s frame followed by the 3 s frame. Both connections then received 4 s. | Pass |
| Client disconnects during a push | The slow connection closed while its 5 s send was blocked. Its route exited, and the fast connection received 6 s. | Pass |

All three cases met their recorded expectations at the ASGI boundary. Browser rendering and TCP buffering were outside this probe's scope. [Windows run log](../../evidence/C4-client-isolation.txt)

## Reproduction

From the repository root, run `python -m qa.probes.stream.client_isolation`.
