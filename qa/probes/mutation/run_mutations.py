"""D-1 / D-3 mutation runner. Owner: Cuong, WS-D.

Applies one mutation at a time (mutations.py) in throwaway git worktrees of b05f50b, runs
Team 3's whole suite there with plain ``pytest -q``, and writes for each mutation

    qa/evidence/D1-mutation-<id>.txt     the diff, the pytest summary and the failing tests

plus one line per run in qa/evidence/D1-mutation-results.json. Team 3's files in this
checkout are never touched. From the repo root:

    python qa/probes/mutation/run_mutations.py                 # everything, 10 at a time
    python qa/probes/mutation/run_mutations.py C19 G19         # only these
    python qa/probes/mutation/run_mutations.py --show C19      # print the diff, run nothing
"""

import argparse
import difflib
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mutations import ALL, Mutation  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "qa" / "evidence"
RESULTS = EVIDENCE / "D1-mutation-results.json"
COMMIT = "b05f50b"
TIMEOUT_S = 1200


def git(*args: str, cwd: Path = ROOT) -> str:
    done = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
    )
    return done.stdout


def mutated(m: Mutation) -> tuple[str, str]:
    """(original, mutated) text of the file at b05f50b. Fails if the target is ambiguous."""
    before = git("show", f"{COMMIT}:{m.file}")
    if before.count(m.old) != 1:
        raise SystemExit(f"{m.id}: target occurs {before.count(m.old)} times in {m.file}")
    after = before.replace(m.old, m.new)
    if before.count("\n") != after.count("\n"):
        raise SystemExit(f"{m.id}: the mutation changes the number of lines")
    return before, after


def diff(m: Mutation) -> str:
    before, after = mutated(m)
    lines = difflib.unified_diff(
        before.splitlines(), after.splitlines(), f"a/{m.file}", f"b/{m.file}", lineterm="", n=1
    )
    return "\n".join(lines)


def verdict(m: Mutation, code: int) -> str:
    if m.id == "C00":
        return "CONTROL - nothing changed, suite " + ("green" if code == 0 else "NOT GREEN")
    return "SURVIVED - no test noticed" if code == 0 else "KILLED"


def run(m: Mutation, tree: Path) -> dict:
    target = tree / m.file
    _, after = mutated(m)
    target.write_text(after, encoding="utf-8", newline="\n")
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    started = time.monotonic()
    command = [sys.executable, "-m", "pytest", "-q", "-rf", "--tb=line", "-p", "no:cacheprovider"]
    try:
        done = subprocess.run(
            command, cwd=tree, env=env, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=TIMEOUT_S,
        )  # fmt: skip
        output, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        output, code = f"TIMEOUT after {TIMEOUT_S} s", -1
    finally:
        git("checkout", "--", ".", cwd=tree)
    failed = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", output, re.M)))
    summary = next(
        (s for s in reversed(output.splitlines()) if re.search(r"passed|failed|error|TIMEOUT", s)),
        f"exit code {code}",
    ).strip()
    result = {
        "id": m.id, "file": m.file, "req": m.req, "srs": m.srs, "exit": code,
        "survived": code == 0, "summary": summary, "failed": failed,
    }  # fmt: skip
    text = [
        f"{m.id}  {m.req}: {m.srs}",
        f"commit {COMMIT}, Python {sys.version.split()[0]}, {sys.platform}, "
        f"{time.monotonic() - started:.0f} s",
        "",
        diff(m),
        "",
        "$ pytest -q",
        summary,
        "",
        f"RESULT: {verdict(m, code)}",
        *(f"FAILED {name}" for name in failed),
    ]
    evidence = EVIDENCE / f"D1-mutation-{m.id}.txt"
    evidence.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ids", nargs="*", help="mutation ids (default: all)")
    parser.add_argument("--show", action="store_true", help="print the diffs and stop")
    parser.add_argument("--jobs", type=int, default=10)
    args = parser.parse_args()
    unknown = set(args.ids) - {m.id for m in ALL}
    if unknown:
        raise SystemExit(f"unknown mutation ids: {sorted(unknown)}")
    chosen = [m for m in ALL if not args.ids or m.id in args.ids]
    for m in chosen:
        mutated(m)  # check every target before starting anything
    if args.show:
        for m in chosen:
            print(f"# {m.id}  {m.req}: {m.srs}\n{diff(m)}\n")
        return

    results = {}
    with tempfile.TemporaryDirectory(prefix="g3-mutation-", ignore_cleanup_errors=True) as tmp:
        trees: queue.Queue[Path] = queue.Queue()
        jobs = min(args.jobs, len(chosen))
        made = [Path(tmp) / f"w{i}" for i in range(jobs)]
        try:
            for tree in made:
                git("worktree", "add", "--detach", str(tree), COMMIT)
                trees.put(tree)

            def work(m: Mutation) -> dict:
                tree = trees.get()
                try:
                    return run(m, tree)
                finally:
                    trees.put(tree)

            with ThreadPoolExecutor(jobs) as pool:
                for r in pool.map(work, chosen):
                    results[r["id"]] = r
                    word = "SURVIVED" if r["survived"] else "killed"
                    print(f"{r['id']}  {word:8}  {r['summary']}", flush=True)
        finally:
            for tree in made:
                if tree.exists():
                    git("worktree", "remove", "--force", str(tree))
    if RESULTS.exists():  # keep the mutations this call did not run
        results = {r["id"]: r for r in json.loads(RESULTS.read_text(encoding="utf-8"))} | results
    ordered = [results[m.id] for m in ALL if m.id in results]
    RESULTS.write_text(json.dumps(ordered, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
