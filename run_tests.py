"""Test runner: runs every .ml program in tests/ and public/ and writes results.txt.

    python run_tests.py

Each test file starts with comment lines of the form

    # expect ast: (+ 1 2)
    # expect check: OK
    # expect static: 3
    # expect dynamic: 3

For every such line the matching command is run and its actual output is
compared with the expected text. The program, command, actual output and
PASS/FAIL are written to results.txt (the content of report Appendix C).

NOTE: this is our own stand-in written to the format described in the
brief. If the starter-kit run_tests.py from the LMS uses a different
"# expect" syntax, regenerate results.txt with the starter-kit script.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

COMMANDS = {
    "ast": ["ast"],
    "check": ["check"],
    "static": ["run", "--scope=static"],
    "dynamic": ["run", "--scope=dynamic"],
}


def read_expectations(path: Path) -> list[tuple[str, str]]:
    expectations = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# expect "):
            command, _, expected = line[len("# expect "):].partition(":")
            expectations.append((command.strip(), expected.strip()))
    return expectations


def run_command(command: str, path: Path) -> tuple[str, str]:
    sub, *flags = COMMANDS[command]
    rel = path.relative_to(ROOT).as_posix()
    shown = " ".join(["python", "minilang.py", sub, rel, *flags])
    done = subprocess.run(
        [sys.executable, "minilang.py", sub, rel, *flags],
        cwd=ROOT, capture_output=True, text=True,
    )
    return shown, (done.stdout + done.stderr).strip()


def main() -> int:
    files = sorted((ROOT / "public").glob("*.ml")) + sorted((ROOT / "tests").glob("*.ml"))
    out, passed, failed = [], 0, 0

    for path in files:
        out.append("=" * 72)
        out.append(path.relative_to(ROOT).as_posix())
        out.append("-" * 72)
        out.append(path.read_text(encoding="utf-8").rstrip())
        out.append("-" * 72)
        for command, expected in read_expectations(path):
            shown, actual = run_command(command, path)
            ok = actual == expected
            passed, failed = passed + ok, failed + (not ok)
            out.append(f"$ {shown}")
            out.append(actual)
            out.append("[PASS]" if ok else f"[FAIL] expected: {expected}")
        out.append("")

    out.append(f"SUMMARY: {passed} passed, {failed} failed")
    (ROOT / "results.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(out[-1])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
