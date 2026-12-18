"""`del` targets the translator cannot store back are refused with a message, not dropped.

`del box.item` (an attribute) and `del grid[0][1:]` (a slice of anything but a plain name) used to
lower to `let _ := ()`, so the program translated and kept the value. `del grid[0][1]` (an index into
a nested list) is stored back through its receiver and must still translate.

Run with `uv run python tests/test_del_targets.py` (it boots one Lean backend for all of them).
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pastalean import Session  # noqa: E402

REFUSED = "del on this target is not supported"

# name: (program, text the strict translation error must contain, or None if it must translate)
CASES = {
    "attribute": ('''
class Box:
    def __init__(self, item: int):
        self.item = item


def main():
    box = Box(1)
    del box.item
    print("deleted")


if __name__ == "__main__":
    main()
''', REFUSED),
    "slice of a nested list": ('''
def main():
    grid = [[1, 2, 3], [4, 5, 6]]
    del grid[0][1:]
    print(grid)


if __name__ == "__main__":
    main()
''', REFUSED),
    "index of a nested list": ('''
def main():
    grid = [[1, 2, 3], [4, 5, 6]]
    del grid[0][1]
    print(grid)


if __name__ == "__main__":
    main()
''', None),
}


def main() -> int:
    failures = 0
    with tempfile.TemporaryDirectory() as tmp, Session(best_effort=False) as session:
        for i, (name, (program, expected)) in enumerate(CASES.items()):
            path = Path(tmp) / f"case{i}.py"
            path.write_text(program.lstrip(), encoding="utf-8")
            result = session.translate_file(path)
            if expected is None:
                ok = result.ok
            else:
                ok = not result.ok and expected in (result.error or "")
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f": {result.error}"))
    print(f"{len(CASES) - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
