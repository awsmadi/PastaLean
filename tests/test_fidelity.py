"""Differential fidelity checks: for each case, `pastalean run` must print what CPython prints. Cases are found by
layout, not listed:

- `example_scripts/fidelity/**/<name>.py` with `<name>.expected` beside it (PALC translates and compile-checks
  these programs too);
- `tests/fidelity_modules/<name>/` holding `main.py`, its sibling modules and `expected.txt`;
- `tests/fidelity_reject/<name>.py` with `<name>.error` beside it: `pastalean translate --strict` must fail with a
  message that contains the text in that file.

CPython's own output must equal the expectation too, so a wrong expectation cannot hide. A case that imports
`contracts` gets the repository's contract markers under CPython from a copy made in a temporary directory.

Run with `uv run python tests/test_fidelity.py [--filter TEXT] [--jobs N] [--timeout SECONDS] [--list]`.
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SINGLE_DIR = ROOT / "example_scripts" / "fidelity"
MODULES_DIR = ROOT / "tests" / "fidelity_modules"
REJECT_DIR = ROOT / "tests" / "fidelity_reject"
CONTRACT_MARKERS = ROOT / "src" / "transpile" / "contract_passta.py"  # imports only typing

MAX_DIFF_LINES = 20
MAX_STDERR_LINES = 15
MAX_WIDTH = 200
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
CONTRACTS_IMPORT = re.compile(r"\bfrom[ \t]+contracts[ \t]+import\b|\bimport[ \t]+contracts\b")


@dataclass(frozen=True)
class Case:
    name: str       # repo-relative path without its suffix: what --filter matches and --list prints
    kind: str       # "single", "modules" or "reject"
    program: Path   # the program to run, or to translate for a "reject" case
    expected: Path  # CPython's stdout for it; for a "reject" case, text the translation error must contain


@dataclass
class Run:
    code: int | None  # exit status; None when the command was killed at the timeout
    out: bytes
    err: bytes


@dataclass(frozen=True)
class Options:
    pastalean: list[str]  # the command that starts pastalean
    timeout: float        # limit for each command, in seconds
    shim_dir: Path        # holds contracts.py, for the cases that import `contracts`


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def discover() -> tuple[list[Case], list[str]]:
    """Every case under the three layouts, sorted by name, and a note for each half-written one."""
    cases: list[Case] = []
    notes: list[str] = []
    if SINGLE_DIR.is_dir():
        for program in sorted(p for p in SINGLE_DIR.rglob("*.py") if p.is_file()):
            expected = program.with_suffix(".expected")
            if expected.is_file():
                cases.append(Case(rel(program.with_suffix("")), "single", program, expected))
            else:
                notes.append(f"{rel(program)}: no {expected.name} beside it, so it is not a case")
        for expected in sorted(SINGLE_DIR.rglob("*.expected")):
            if not expected.with_suffix(".py").is_file():
                notes.append(f"{rel(expected)}: no {expected.stem}.py beside it")
    if MODULES_DIR.is_dir():
        for directory in sorted(p for p in MODULES_DIR.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
            program, expected = directory / "main.py", directory / "expected.txt"
            if program.is_file() and expected.is_file():
                cases.append(Case(rel(directory), "modules", program, expected))
            else:
                notes.append(f"{rel(directory)}: needs both main.py and expected.txt to be a case")
    if REJECT_DIR.is_dir():
        for program in sorted(REJECT_DIR.glob("*.py")):
            expected = program.with_suffix(".error")
            if expected.is_file():
                cases.append(Case(rel(program.with_suffix("")), "reject", program, expected))
            else:
                notes.append(f"{rel(program)}: no {expected.name} beside it, so it is not a case")
        for expected in sorted(REJECT_DIR.glob("*.error")):
            if not expected.with_suffix(".py").is_file():
                notes.append(f"{rel(expected)}: no {expected.stem}.py beside it")
    cases.sort(key=lambda c: c.name)
    return cases, notes


# ---- running commands

_live: set[subprocess.Popen] = set()
_live_lock = threading.Lock()
_stopping = threading.Event()


def kill_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def kill_live() -> None:
    with _live_lock:
        procs = list(_live)
    for proc in procs:
        if proc.returncode is None:
            kill_group(proc)


def run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: float) -> Run:
    """Run `cmd` with stdin closed and its output captured. `uv run` and `lake` start grandchildren, so each
    command gets its own process group and a timeout kills the whole group."""
    if _stopping.is_set():
        return Run(130, b"", b"interrupted")
    try:
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, start_new_session=True)
    except OSError as e:
        return Run(127, b"", f"cannot start {cmd[0]}: {e}".encode())
    with _live_lock:
        _live.add(proc)
    if _stopping.is_set():  # the interrupt came after the check above and before kill_live() saw this process
        kill_group(proc)
    try:
        try:
            out, err = proc.communicate(timeout=timeout)
            return Run(proc.returncode, out, err)
        except subprocess.TimeoutExpired:
            kill_group(proc)
            try:
                out, err = proc.communicate(timeout=30)
            except subprocess.TimeoutExpired:  # a process that left the group still holds the pipes
                out, err = b"", b""
            return Run(None, out, err)
    finally:
        with _live_lock:
            _live.discard(proc)


def pastalean_env() -> dict[str, str]:
    env = dict(os.environ)
    env.setdefault("PASTALEAN_NO_DAEMON", "1")
    return env


def cpython_env(shim_dir: Path | None) -> dict[str, str]:
    """The caller's environment without PYTHON* variables (a PYTHONPATH could shadow a case's own modules), with a
    fixed hash seed and, when given, `shim_dir` as the whole PYTHONPATH. `-I` ignores PYTHON* variables altogether,
    so these reach the `-s` runs only."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env["PYTHONHASHSEED"] = "0"
    if shim_dir is not None:
        env["PYTHONPATH"] = str(shim_dir)
    return env


# ---- reports

def tidy(line: str) -> str:
    """One line for a report: control characters spelled out, a long line cut."""
    line = CONTROL_CHARS.sub(lambda m: f"\\x{ord(m.group()):02x}", line)
    return line if len(line) <= MAX_WIDTH else line[:MAX_WIDTH] + "..."


def lines_of(data: bytes) -> list[str]:
    """The text lines of `data`, split at newlines only; each keeps its newline, a last line without one stays bare."""
    parts = data.decode("utf-8", "backslashreplace").split("\n")
    lines = [part + "\n" for part in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def show_diff(want: bytes, got: bytes, want_name: str, got_name: str) -> list[str]:
    """A unified diff of two outputs, cut to MAX_DIFF_LINES lines; a missing final newline is marked as `diff` does."""
    diff = list(difflib.unified_diff(lines_of(want), lines_of(got), want_name, got_name, n=1, lineterm=""))
    if not diff:
        return ["the outputs differ in bytes that a text diff cannot show"]
    shown = diff[:2]
    for line in diff[2:]:
        if line.startswith("@@"):
            shown.append(line)
        elif line.endswith("\n"):
            shown.append(tidy(line[:-1]))
        else:
            shown.extend([tidy(line), "\\ No newline at end of file"])
    if len(shown) > MAX_DIFF_LINES:
        shown = shown[:MAX_DIFF_LINES - 1] + [f"... {len(shown) - MAX_DIFF_LINES + 1} more diff lines"]
    return shown


def output_tail(data: bytes) -> list[str]:
    """The last MAX_STDERR_LINES lines of a command's error output, under a heading."""
    text = data.decode("utf-8", "backslashreplace").rstrip()
    if not text:
        return ["stderr was empty"]
    lines = text.split("\n")[-MAX_STDERR_LINES:]
    return [f"stderr (last {len(lines)} lines):", *[tidy(line) for line in lines]]


def outcome(r: Run, what: str, timeout: float) -> str:
    if r.code is None:
        return f"{what} timed out after {timeout:g}s"
    if r.code < 0:
        return f"{what} was killed by signal {-r.code}"
    return f"{what} exited with status {r.code}"


# ---- the checks

def imports_contracts(case: Case) -> bool:
    """Whether a source of the case imports `contracts`; for a case directory, every .py file in it counts."""
    sources = case.program.parent.rglob("*.py") if case.kind == "modules" else [case.program]
    return any(CONTRACTS_IMPORT.search(p.read_text(encoding="utf-8", errors="replace")) for p in sources)


def check_program(case: Case, opts: Options) -> list[str]:
    """CPython's output must equal the expectation, and `pastalean run` must print the same."""
    want = case.expected.read_bytes()
    if not want:
        return [f"{case.expected.name} is empty; a case must print something"]
    shim = imports_contracts(case)
    # `-I` ignores PYTHONPATH and drops the program's own directory from sys.path, so a case with sibling modules or
    # a `contracts` import runs with `-s` instead: sys.path is its own directory first, then the shim directory.
    flags = ["-I", "-B"] if case.kind == "single" and not shim else ["-s", "-B"]
    py = run([sys.executable, *flags, "-X", "utf8", str(case.program)], case.program.parent,
             cpython_env(opts.shim_dir if shim else None), opts.timeout)
    if py.code != 0:
        return [outcome(py, "CPython", opts.timeout), *output_tail(py.err)]
    if py.out != want:
        return [f"CPython's output differs from {case.expected.name}",
                *show_diff(want, py.out, case.expected.name, "CPython")]
    got = run([*opts.pastalean, "run", str(case.program)], ROOT, pastalean_env(), opts.timeout)
    problems: list[str] = []
    if got.code != 0:
        problems.append(outcome(got, "pastalean run", opts.timeout))
    if got.out != py.out:
        if got.code != 0 and not got.out:
            problems.append("pastalean printed nothing")
        else:
            problems.append("pastalean's output differs from CPython's")
            problems += show_diff(py.out, got.out, "CPython", "pastalean")
    if got.code != 0 or (problems and got.err.strip()):
        problems += output_tail(got.err)
    return problems


def check_reject(case: Case, opts: Options) -> list[str]:
    """`pastalean translate --strict` must fail, with a message that contains the text of the `.error` file."""
    needle = case.expected.read_text(encoding="utf-8").strip()
    if not needle:
        return [f"{case.expected.name} is empty; it must hold text that the error contains"]
    r = run([*opts.pastalean, "translate", str(case.program), "--strict", "--no-check"], ROOT, pastalean_env(),
            opts.timeout)
    if r.code is None:
        return [outcome(r, "pastalean translate", opts.timeout)]
    if r.code == 0:
        return [f"translated without an error; expected a rejection containing {needle!r}"]
    if needle not in (r.out + r.err).decode("utf-8", "replace"):
        return [f"{outcome(r, 'pastalean translate', opts.timeout)}, but its output does not contain {needle!r}",
                *output_tail(r.out + r.err)]
    return []


def check(case: Case, opts: Options) -> list[str]:
    """Run one case: the problems found, or an empty list when it passes."""
    try:
        check_case = check_reject if case.kind == "reject" else check_program
        return check_case(case, opts)
    except Exception as e:  # noqa: BLE001 - a broken case must not hide the others
        return [f"harness error: {type(e).__name__}: {e}"]


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Differential fidelity checks of pastalean against CPython.")
    parser.add_argument("--filter", default="", metavar="TEXT", help="only cases whose name contains TEXT")
    parser.add_argument("--jobs", type=int, default=4, metavar="N", help="cases run at once (default 4)")
    parser.add_argument("--timeout", type=float, default=900.0, metavar="SECONDS",
                        help="limit for each command, in seconds (default 900)")
    parser.add_argument("--list", action="store_true", help="print the case names and exit")
    parser.add_argument("--pastalean", default="uv run pastalean", metavar="CMD",
                        help="command that starts pastalean (default 'uv run pastalean')")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    try:
        args.pastalean = shlex.split(args.pastalean)
    except ValueError as e:
        parser.error(f"--pastalean: {e}")
    if not args.pastalean:
        parser.error("--pastalean must not be empty")
    return args


def run_cases(cases: list[Case], opts: Options, jobs: int) -> int:
    """Run the cases `jobs` at a time, report them in order, and return the exit status."""
    passed = failed = 0
    pool = ThreadPoolExecutor(max_workers=jobs)
    try:
        for case, problems in zip(cases, pool.map(lambda c: check(c, opts), cases)):
            if problems:
                failed += 1
                print(f"FAIL {case.name}")
                for line in problems:
                    print(f"     {line}")
            else:
                passed += 1
                print(f"ok   {case.name}")
            sys.stdout.flush()
    except KeyboardInterrupt:
        _stopping.set()
        pool.shutdown(wait=False, cancel_futures=True)
        kill_live()
        return 130
    pool.shutdown()
    print(f"RESULT: {passed} passed, {failed} failed, {passed + failed} total")
    return 0 if failed == 0 else 1


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    cases, notes = discover()
    for note in notes:
        print(f"warning: {note}", file=sys.stderr)
    cases = [case for case in cases if args.filter in case.name]
    if args.list:
        for case in cases:
            print(case.name)
        return 0
    if not cases:
        print("no fidelity cases found" + (f" matching {args.filter!r}" if args.filter else ""))
        print("RESULT: 0 passed, 0 failed, 0 total")
        return 1
    with tempfile.TemporaryDirectory(prefix="fidelity-contracts-") as shim_dir:
        shutil.copyfile(CONTRACT_MARKERS, Path(shim_dir) / "contracts.py")
        return run_cases(cases, Options(args.pastalean, args.timeout, Path(shim_dir)), args.jobs)


def stop_on_sigterm(signum, frame) -> None:
    """SIGTERM, as a timeout wrapper sends it, takes the same path as Ctrl-C, so the commands started here die too."""
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_on_sigterm)
    raise SystemExit(main())
