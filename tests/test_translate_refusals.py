#!/usr/bin/env python3
"""Statements the translator refuses instead of dropping them.

A refused case must fail strict translation (`pastalean translate --strict`) with an error that says
what to do instead, and must leave a `pyUnsupported` placeholder under the default best-effort mode.
A control case must still translate.

Needs the Lean backend, so run `lake build` first.
Run: `uv run python tests/test_translate_refusals.py`.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from pastalean import Session

FAILURES: list[str] = []


def program(tmp: Path, stem: str, source: str) -> Path:
    path = tmp / f"{stem}.py"
    path.write_text(source, encoding="utf-8")
    return path


def expect_refused(session: Session, name: str, path: Path, needle: str) -> None:
    result = session.translate_file(path)
    if result.ok:
        FAILURES.append(f"{name}: translated; expected an error containing {needle!r}")
    elif needle not in (result.error or ""):
        FAILURES.append(f"{name}: expected an error containing {needle!r}, got {result.error!r}")


def expect_placeholder(session: Session, name: str, path: Path, node_type: str) -> None:
    result = session.translate_file(path, best_effort=True)
    if not result.ok:
        FAILURES.append(f"{name}: best-effort translation failed: {result.error!r}")
    elif f"unsupported {node_type}" not in (result.lean_code or ""):
        FAILURES.append(f"{name}: best-effort translation has no placeholder for the {node_type}")


def expect_translates(session: Session, name: str, path: Path) -> None:
    result = session.translate_file(path)
    if not result.ok:
        FAILURES.append(f"{name}: expected a translation, got {result.error!r}")


# -- module-level `del` -------------------------------------------------------------------------
# A module-level value is a Lean `def`, so a `del` that changes it in place has nowhere to store the
# change. Emitting it as a no-op keeps the key or element that the Python program removed.

DEL_KEY = """
d = {"a": 1, "b": 2}
del d["a"]


def main():
    print(len(d))


if __name__ == "__main__":
    main()
"""

DEL_INDEX = """
xs = [1, 2, 3]
del xs[0]


def main():
    print(xs)


if __name__ == "__main__":
    main()
"""

# Controls: `del` of a plain name only unbinds it, and inside a function the container is a local
# that the shortened value is assigned back to.
DEL_NAME = """
v = "t"
del v
"""

DEL_KEY_IN_FUNCTION = """
def main():
    d = {"a": 1, "b": 2}
    del d["a"]
    print(len(d))


if __name__ == "__main__":
    main()
"""

INSIDE_A_FUNCTION = "put it inside a function"

with tempfile.TemporaryDirectory() as td, Session(best_effort=False) as session:
    tmp = Path(td)
    del_key = program(tmp, "del_key", DEL_KEY)
    expect_refused(session, "module-level del of a dict key", del_key, INSIDE_A_FUNCTION)
    expect_refused(session, "module-level del of a list element",
                   program(tmp, "del_index", DEL_INDEX), INSIDE_A_FUNCTION)
    expect_placeholder(session, "module-level del under best effort", del_key, "Delete")
    expect_translates(session, "module-level del of a name", program(tmp, "del_name", DEL_NAME))
    expect_translates(session, "del of a dict key inside a function",
                      program(tmp, "del_key_in_function", DEL_KEY_IN_FUNCTION))


if FAILURES:
    print(f"{len(FAILURES)} FAILURE(S):")
    for f in FAILURES:
        print("  - " + f)
    raise SystemExit(1)
print("translate refusals: all tests passed")
