"""F-60 probe: does AGE_LIMIT change anything Dispatch does? Owner: Cuong, WS-D.

SRS DC-06 / NFR-03 (written before the run): AGE_LIMIT = 60 s *triggers* protection of an old
hall call. So on traffic where many calls wait longer than 60 s, a system with the limit at
60 s must behave differently from one where the limit can never be reached.

The probe patches the constant in memory (no file is changed), runs the same traffic with
AGE_LIMIT_S = 0, 60 and 1e9 s on the real modules and compares the full event logs.
From the repo root:

    python qa/probes/mutation/probe_age_limit.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import dispatch.controller as controller  # noqa: E402
from app.modules import module_set  # noqa: E402
from scenarios.traffic import random_traffic  # noqa: E402
from simulation.engine import Engine  # noqa: E402

LIMITS = (60.0, 0.0, 1e9)
SEEDS = (1, 2, 3, 101, 102)


def run(seed: int, limit: float) -> tuple[str, int]:
    controller.AGE_LIMIT_S = limit
    engine = Engine(module_set("real", "real", "real")[0], random_traffic(seed, trace_s=1800))
    engine.run_to_end()
    return engine.log_sha256(), sum(w >= 60.0 for w in engine.observer.waits)


def main() -> None:
    same = True
    for seed in SEEDS:
        runs = {limit: run(seed, limit) for limit in LIMITS}
        print(f"traffic seed {seed}: {runs[60.0][1]} calls waited 60 s or more")
        for limit, (sha, _) in runs.items():
            print(f"    AGE_LIMIT_S = {limit:<12g} log sha256 {sha[:16]}")
        same &= len({sha for sha, _ in runs.values()}) == 1
    print("RESULT:", "IDENTICAL - AGE_LIMIT has no effect" if same else "the limit changes the run")


if __name__ == "__main__":
    main()
