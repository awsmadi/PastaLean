"""Unit checks for literals the runtime has no type for. A `bytes` or `complex` constant must be
refused with a message that names the construct and its line, instead of failing later when the
JSON IR is dumped. No Lean backend needed.

Run with `uv run python tests/test_unsupported_literals.py`.
"""

from __future__ import annotations

import json

from pastalean.transpile import driver

# Raw strings: the escapes below belong to the Python program under test.
BYTES_LOCAL = r'''def probe() -> int:
    x = b"\n"
    return 1
'''

BYTES_IN_EXPRESSION = r'''def probe() -> int:
    return len(b"ab")
'''

COMPLEX_LOCAL = r'''def probe() -> int:
    z = 1j
    return 1
'''

STR_WITH_ESCAPE = r'''def probe() -> int:
    s = "\n"
    return len(s)
'''


class NoBackend:
    """Stands in for the Lean backend: these translations have to stop before they need one."""

    def library_info(self):
        raise RuntimeError("no Lean backend in this test")


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def strict_error(source):
    """The exception that a strict (not best-effort) translation of `source` raises, or None."""
    try:
        driver.translate_to_json(source, best_effort=False)
    except Exception as err:  # noqa: BLE001  (the caller checks which exception it is)
        return err
    return None


def check_refused(source, want):
    err = strict_error(source)
    check(isinstance(err, NotImplementedError),
          f"expected NotImplementedError, got {type(err).__name__}: {err}")
    check(str(err).startswith(want), f"expected a message starting {want!r}, got {str(err)!r}")


def test_bytes_local():
    check_refused(BYTES_LOCAL, "line 2: bytes literals are not supported")


def test_bytes_in_expression():
    check_refused(BYTES_IN_EXPRESSION, "line 2: bytes literals are not supported")


def test_complex_local():
    check_refused(COMPLEX_LOCAL, "line 2: complex literals are not supported")


def test_translate_to_lean_returns_the_error():
    try:
        raw = driver.translate_to_lean(BYTES_LOCAL, best_effort=False, client=NoBackend())
    except Exception as err:  # noqa: BLE001
        raise AssertionError(f"translate_to_lean raised {type(err).__name__}: {err}") from None
    check(isinstance(raw, dict) and raw.get("result") is False, f"expected a failed result, got {raw!r}")
    error = str(raw.get("error", ""))
    check(error.startswith("line 2: bytes literals are not supported"), f"unexpected error text: {error!r}")


def test_best_effort_degrades_only_the_statement():
    try:
        ir = json.loads(driver.translate_to_json(BYTES_LOCAL, best_effort=True))
    except Exception as err:  # noqa: BLE001
        raise AssertionError(f"best-effort translation raised {type(err).__name__}: {err}") from None
    check(ir.get("node_type") == "Module", f"expected a Module, got {ir.get('node_type')!r}")
    check(driver._LAST_UNSUPPORTED == ['x = b"\\n"'],
          f"expected only the bytes assignment to be degraded, got {driver._LAST_UNSUPPORTED}")


def test_str_with_escape_still_translates():
    err = strict_error(STR_WITH_ESCAPE)
    check(err is None, f"a str literal was refused: {type(err).__name__}: {err}")


def main() -> int:
    failures = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except AssertionError as e:
                failures += 1
                print(f"FAIL {name}: {e}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
