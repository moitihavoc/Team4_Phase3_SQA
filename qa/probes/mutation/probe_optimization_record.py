"""F-61 probe: is the approval decision recorded with the optimization run? Owner: Cuong, WS-D.

SRS NFR-06 (written before the run): "Offline SATSA runs shall record candidate configurations,
scenario IDs, optimizer seeds, fitness values, invalid candidates, held-out evaluation metrics
and Control Center approval decisions." LOG-04 adds "approval status". So after a run has been
approved by the supervisor, some stored record of that run must say APPROVED (or ACTIVE).
From the repo root (about one minute, SATSA on the quick trace, exactly what the UI starts):

    python qa/probes/mutation/probe_optimization_record.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from app.modules import module_set  # noqa: E402
from app.runner import SimRunner  # noqa: E402
from contracts.enums import Role  # noqa: E402
from contracts.messages import PolicyDecision  # noqa: E402
from contracts.runtime import SimCommand  # noqa: E402


def stored_files() -> dict[str, int]:
    skip = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "qa"}
    return {
        p.relative_to(ROOT).as_posix(): p.stat().st_mtime_ns
        for p in ROOT.rglob("*")
        if p.is_file() and not skip & set(p.relative_to(ROOT).parts)
    }


def main() -> None:
    before = stored_files()
    runner = SimRunner(module_set("real", "real", "real")[0], "AT-01")
    runner.control(SimCommand.START)
    runner.control(SimCommand.OPTIMIZE, method="SATSA", quick=True)
    runner.wait_for_optimizations()
    runner.tick(0.5)
    run_id = runner.snapshot()["optimization"]["runs"][0]["run_id"]
    runner.submit(PolicyDecision(t_sim=0.0, run_id=run_id, approve=True, role=Role.SUPERVISOR))
    runner.tick(0.5)
    run = runner.snapshot()["optimization"]["runs"][0]
    print("1. run started from the UI, then approved by the supervisor")
    print(f"     snapshot (memory)        : {run_id} best={run['best']} decision={run['decision']}")
    after = stored_files()
    changed = sorted(f for f in after if before.get(f) != after[f])
    print(f"     files written by the run : {changed}")

    print("2. the stored record of the offline study, results/optimization_runs.jsonl")
    lines = (ROOT / "results" / "optimization_runs.jsonl").read_text(encoding="utf-8").splitlines()
    approvals = [json.loads(line) for line in lines if '"type": "approval"' in line]
    print(f"     approval records         : {approvals}")
    writer = (ROOT / "optimization" / "report.py").read_text(encoding="utf-8")
    statuses = [line.strip() for line in writer.splitlines() if '"type": "approval"' in line]
    print(f"     the only writer          : {statuses}")


if __name__ == "__main__":
    main()
