"""A comprehension whose element returns a value and changes state (`heappop(h)`) is translated by
opening it into a loop, which is sound only where the comprehension is evaluated once. Under a
condition it cannot be opened, so `pastalean translate --strict` must stop with the message for
state-changing comprehension elements. Each case below puts one such `heapq` member (CPython's
private max-heap half included) in a comprehension under a conditional expression.

Run with `uv run python tests/test_comprehension_refusals.py`.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MESSAGE = "comprehension element changes state"

PROGRAM = """import heapq
from heapq import heapify, heappop, heapreplace, heappushpop


def main():
    h = [4, 1, 7]
    {setup}
    vals = [3, -2, 9]
    out = [{element} for v in vals] if len(vals) > 0 else []
    print(out, h)


if __name__ == "__main__":
    main()
"""

# (case name, statement that builds the heap, comprehension element)
CASES = [
    ("heappop", "heapify(h)", "heappop(h)"),
    ("heapreplace", "heapify(h)", "heapreplace(h, v)"),
    ("heappushpop", "heapify(h)", "heappushpop(h, v)"),
    ("_heappop_max", "heapq._heapify_max(h)", "heapq._heappop_max(h)"),
    ("_heapreplace_max", "heapq._heapify_max(h)", "heapq._heapreplace_max(h, v)"),
]


def main() -> int:
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, setup, element in CASES:
            prog = Path(tmp) / f"{name.strip('_')}_in_conditional_comprehension.py"
            prog.write_text(PROGRAM.format(setup=setup, element=element), encoding="utf-8")
            out = Path(tmp) / f"{prog.stem}.lean"
            res = subprocess.run(["uv", "run", "pastalean", "translate", str(prog), "--strict",
                                  "--no-check", "-o", str(out)],
                                 capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=ROOT)
            if res.returncode != 0 and MESSAGE in res.stderr:
                print(f"ok   {name}")
            else:
                failures += 1
                print(f"FAIL {name}: exit {res.returncode}, expected {MESSAGE!r}\n{res.stderr}")
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
