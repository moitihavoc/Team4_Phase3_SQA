"""B-10 Reset in the middle of a run: to the same scenario and to a different one.

Requirement: SIM-03, AC-002-2, LOG-02 (repeatable recorded sequence).
EXPECTED (written before running): SIM-03: reset returns to the declared initial fleet.
(a) AT-02 run to t=30, then reset (same scenario) and run to the end: the log sha256 equals
that of a fresh AT-02 run, and the snapshot right after the reset has t=0, no calls and P1 at
31. (b) AT-02 run to t=30, then reset to AT-01 and run to the end: the sha256 equals a fresh
AT-01 run (README: c97858644329...f979), so nothing from the abandoned run leaks through.

Run from the repo root:  python qa/probes/scenarios/B10_reset_mid_run.py
"""

from _probe import car, expect, make, verdict

from scenarios.acceptance import at01, at02

fresh02 = make("B-10-fresh02", at02())
fresh02.advance_to(fresh02.end_t)
fresh01 = make("B-10-fresh01", at01())
fresh01.advance_to(fresh01.end_t)

a = make("B-10a", at02())
a.advance_to(30.0)
a.reset()
s0 = a.snapshot()
print(f"(a) after reset: t={s0['t_sim']} calls={len(s0['calls'])} "
      f"P1 floor={car(s0, 'P1')['floor_display']}")
expect("(a) snapshot after reset is the initial state",
       s0["t_sim"] == 0 and not s0["calls"] and car(s0, "P1")["floor_display"] == 31)
a.start()
a.advance_to(a.end_t)
print(f"(a) fresh AT-02 {fresh02.log_sha256()}\n    after reset {a.log_sha256()}")
expect("(a) same sha256 as a fresh AT-02 run", a.log_sha256() == fresh02.log_sha256())

b = make("B-10b", at02())
b.advance_to(30.0)
b.reset(at01())
b.start()
b.advance_to(b.end_t)
print(f"(b) fresh AT-01 {fresh01.log_sha256()}\n    after reset {b.log_sha256()}")
expect("(b) same sha256 as a fresh AT-01 run", b.log_sha256() == fresh01.log_sha256())
verdict()
