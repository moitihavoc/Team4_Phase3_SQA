"""WS-C1 statistics: how much of Team 3's API layer the C1 probes exercise, and their pass rate.

Run from the repo root (needs the `coverage` package in the venv; not in requirements.txt):
    python qa/probes/api/c1_stats.py

Runs every C1 probe in its own process under `coverage run --branch`, combines the data and
reports, for Team 3's API layer (`api/`): statements, condition branches and functions
executed. Coverage data goes to a temp folder, never into Team 3's files.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PROBES = [
    "role_matrix",
    "role_claims",
    "malformed_input",
    "f40_negative_weight",
    "f41_infinite_load",
    "f42_self_declared_role",
    "f43_door_any_car",
    "f44_unknown_car",
    "f45_replay_any_path",
]
SOURCE = "api"


def main() -> None:
    tmp = Path(tempfile.mkdtemp())
    env = {**os.environ, "COVERAGE_FILE": str(tmp / ".coverage")}
    for name in PROBES:
        cmd = [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--branch",
            "--parallel-mode",
            f"--source={SOURCE}",
            f"qa/probes/api/{name}.py",
        ]
        done = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True)
        print(f"{name:24} exit {done.returncode}")
    subprocess.run([sys.executable, "-m", "coverage", "combine", "-q"], cwd=REPO, env=env)
    report = tmp / "cov.json"
    subprocess.run(
        [sys.executable, "-m", "coverage", "json", "-q", "-o", str(report)], cwd=REPO, env=env
    )
    data = json.loads(report.read_text())

    print(f"\nTeam 3's API layer ({SOURCE}/), exercised by the {len(PROBES)} C1 probes")
    print(f"{'file':20} {'statements':>14} {'branches':>14} {'functions':>12}")
    tot = {"s": 0, "sc": 0, "b": 0, "bc": 0, "f": 0, "fc": 0}
    for path, info in sorted(data["files"].items()):
        s = info["summary"]
        funcs = [f for n, f in info.get("functions", {}).items() if n]  # "" = module level
        f_hit = sum(1 for f in funcs if f["summary"]["covered_lines"] > 0)
        row = {
            "s": s["num_statements"],
            "sc": s["covered_lines"],
            "b": s["num_branches"],
            "bc": s["covered_branches"],
            "f": len(funcs),
            "fc": f_hit,
        }
        for k in tot:
            tot[k] += row[k]
        print(
            f"{Path(path).name:20} {row['sc']:>5}/{row['s']:<4} ({pct(row['sc'], row['s'])}) "
            f"{row['bc']:>4}/{row['b']:<4} ({pct(row['bc'], row['b'])}) "
            f"{row['fc']:>3}/{row['f']:<3} ({pct(row['fc'], row['f'])})"
        )
    print(
        f"{'total':20} {tot['sc']:>5}/{tot['s']:<4} ({pct(tot['sc'], tot['s'])}) "
        f"{tot['bc']:>4}/{tot['b']:<4} ({pct(tot['bc'], tot['b'])}) "
        f"{tot['fc']:>3}/{tot['f']:<3} ({pct(tot['fc'], tot['f'])})"
    )

    missed = []
    for path, info in sorted(data["files"].items()):
        for name, f in info.get("functions", {}).items():
            if name and f["summary"]["covered_lines"] == 0:
                missed.append(f"{Path(path).name}:{name}")
    print(f"\nfunctions never entered: {', '.join(missed) or 'none'}")


def pct(part: int, whole: int) -> str:
    return f"{100 * part / whole:3.0f}%" if whole else "  - "


if __name__ == "__main__":
    main()
