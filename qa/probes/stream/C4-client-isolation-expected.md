# C-4 — WebSocket client isolation

At product revision `b05f50b`, `api/app.py:14` states that a slow client falls behind only itself. The module documentation in `api/stream.py` says each client has a sender and only the newest waiting snapshot is retained.

Use the application's WebSocket route with two in-process ASGI connections to a real AT-01 runner. Gate one connection's send callback to model a transport that cannot accept another frame. Times below are simulated seconds.

| Case | Expected observation |
|---|---|
| Client stops reading | While one send remains blocked at 1 s, publishing completes and the other client receives the 1, 2 and 3 s snapshots in order. |
| Clients consume at different speeds | When released, the slower client receives its in-flight 1 s frame followed immediately by the latest queued frame at 3 s. Both clients then receive 4 s. |
| Disconnect during a push | Disconnect the slower client with its 5 s send blocked. Its route exits, the incomplete frame is not delivered, and the other client receives 6 s. |

This setup controls ASGI send timing. Browser behaviour and TCP buffering require separate observations.
