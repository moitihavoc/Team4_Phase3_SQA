"""D-3 static audit of Team 3's tests. Owner: Cuong, WS-D.

Lists (1) every test function with no assertion of its own and the helpers it leans on,
(2) how many tests name each SRS requirement ID, and (3) the skipped tests. It reads the
source only and runs nothing. From the repo root:

    python qa/probes/mutation/audit_tests.py
"""

import ast
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GROUPS = "SYS REQ DC CB MOVE DOOR SEN MED FRT EMG SAF CC OPT SIM UI LOG NFR".split()
ID = re.compile(rf"(?:^|_)({'|'.join(GROUPS)})_(\d\d)(?=_|$)")


def checks(node: ast.AST) -> int:
    """Assertions written in this function: ``assert`` and ``pytest.raises``."""
    return sum(
        isinstance(n, ast.Assert)
        or (isinstance(n, ast.Call) and ast.unparse(n.func) in ("pytest.raises", "pytest.fail"))
        for n in ast.walk(node)
    )


def main() -> None:
    tests, named, skips = [], defaultdict(list), []
    for path in sorted((ROOT / "tests").rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        where = path.relative_to(ROOT).as_posix()
        for i, line in enumerate(text.splitlines(), 1):
            if re.search(r"\bskipif\b|pytest\.skip|\bxfail\b|importorskip", line):
                skips.append(f"{where}:{i}: {line.strip()}")
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                tests.append((where, node))
                for group, number in ID.findall(node.name):
                    named[f"{group}-{number}"].append(f"{where}::{node.name}")

    print(f"{len(tests)} test functions")
    bare = [(w, n) for w, n in tests if checks(n) == 0]
    print(f"\n{len(bare)} without an assertion of their own (what they call instead):")
    for where, node in bare:
        calls = {ast.unparse(n.func) for n in ast.walk(node) if isinstance(n, ast.Call)}
        print(f"  {where}:{node.lineno} {node.name}\n      calls: {', '.join(sorted(calls))}")
    print(f"\n{len(named)} requirement IDs are named by a test. Named by exactly one test:")
    for key, where in sorted(named.items()):
        if len(where) == 1:
            print(f"  {key:8} {where[0]}")
    print("\nskip / xfail markers:")
    print("\n".join(f"  {s}" for s in skips))


if __name__ == "__main__":
    main()
