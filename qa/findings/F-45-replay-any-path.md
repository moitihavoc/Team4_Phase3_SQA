# F-45 — /sim/replay opens any file path on the server; a named pipe blocks the request forever

| Field | Value |
|---|---|
| Requirement | D-59 / SIM-03 (replay "a saved event trace"); `api/app.py` docstring (the API drives the engine only through SimControl; every POST answers a CommandResult). |
| Severity | **Medium** — rubric: wrong behaviour at an edge; recovery needs a server restart. Precondition: the client claims OPERATOR (see F-42) and names a path that blocks on open. |
| Environment | commit `b05f50b` (repo HEAD `dcdeb70`, nothing outside `qa/` changed), Python 3.12.6, macOS (Darwin 27.0.0) (named pipe: macOS / Linux) |
| Workstream / owner | WS-C1 / Phuc |
| Checked by | _Nhan — pending_ |

_Possible overlap: Nhan (C-3) tests `/sim/replay` with truncated, edited and foreign traces. This finding is about the path itself. Settle at the sync._

## Steps
```bash
python qa/probes/api/f45_replay_any_path.py
```

## Expected
Only saved traces are replayed, and every replay request answers (OK, or refused with a reason).

## Actual
- `trace` is a file-system path chosen by the client and opened by the server (`app/runner.py:138` `replay(Path(args["trace"]))`). A trace saved outside the repository (a temp folder) replays `IDENTICAL`. `/etc/hosts` and `README.md` are opened and refused `409 UNKNOWN_ID`; their contents are not leaked.
- A named pipe as `trace`: the request **does not answer within 5 s** (it waits forever). The endpoint is `async def` and opens the file synchronously, so on a uvicorn server it also blocks the event loop serving every other client. That last part is inferred from the code; this probe runs in-process.
- Not run on purpose: `/dev/zero` (an unbounded read would exhaust memory on the tester's machine).

## Evidence
- `qa/evidence/F-45-replay-any-path.txt`
