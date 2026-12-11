"""F-45: /sim/replay opens any path on the server; a named pipe blocks the request forever.

Run from the repo root (macOS / Linux):
    python qa/probes/api/f45_replay_any_path.py

Expected (D-59 / SIM-03: replay "a saved event trace"; api/app.py: the API only drives the
engine through SimControl): the client cannot make the server open arbitrary files, and a
replay request always answers (OK, or refused with a reason).
"""

import os
import tempfile
import threading
from pathlib import Path

from _harness import REPO, header, make


def shown(path: str) -> str:
    """Print paths without the local user / temp directory names."""
    p = Path(path)
    if p.is_relative_to(REPO):
        return f"<repo>/{p.relative_to(REPO)}"
    if p.is_relative_to(tempfile.gettempdir()):
        return f"<tmp>/{p.name}"
    return path


def main() -> None:
    header("F-45 /sim/replay opens any server path")
    print("expected: only saved traces are replayed; every request answers\n")
    spy, client = make()
    outside = Path(tempfile.mkdtemp()) / "copied-trace.jsonl"
    engine = spy.runner.engine
    engine.advance_to(20)
    engine.save_trace(outside)
    for path in (str(outside), "/etc/hosts", str(REPO / "README.md")):
        res = client.post("/sim/replay", json={"role": "OPERATOR", "trace": path})
        print(f"trace={shown(path)}: HTTP {res.status_code} {res.json()}")

    fifo = Path(tempfile.mkdtemp()) / "pipe"
    os.mkfifo(fifo)
    spy, client = make()
    reply: dict = {}

    def call() -> None:
        reply["res"] = client.post("/sim/replay", json={"role": "OPERATOR", "trace": str(fifo)})

    worker = threading.Thread(target=call, daemon=True)
    worker.start()
    worker.join(5)
    print(f"trace={shown(str(fifo))} (a named pipe): answered within 5 s: {not worker.is_alive()}")
    print("    the endpoint is `async def` and opens the file synchronously, so on a uvicorn")
    print("    server this request also blocks the event loop that serves every other client")
    if worker.is_alive():
        with open(fifo, "w"):  # release the blocked open() so the probe can exit
            pass
        worker.join(5)


if __name__ == "__main__":
    main()
