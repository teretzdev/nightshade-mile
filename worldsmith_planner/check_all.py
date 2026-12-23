"""Run all three theme self-checks and print one pass/fail table.

Usage:
    python -m worldsmith_planner.check_all

Exit code 0 = every theme passed, 1 = at least one failed.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from .theme_registry import ROOT, SELFCHECKS, load_themes

SUMMARY = re.compile(r"SELF-CHECK (PASSED|FAILED): .*?(\d+) of (\d+)")
TOTAL = re.compile(r"SELF-CHECK (?:PASSED|FAILED): (\d+) of (\d+)")


def run_one(module: str) -> tuple[bool, int, int, str]:
    proc = subprocess.run(
        [sys.executable, "-m", module],
        cwd=ROOT, capture_output=True, text=True, timeout=600,
    )
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    passed = failed = 0
    m = TOTAL.search(out)
    if m:
        passed, total = int(m.group(1)), int(m.group(2))
        failed = total - passed
        ok = proc.returncode == 0 and failed == 0
        return ok, passed, total, out
    fails = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("[FAIL]")]
    return proc.returncode == 0, 0, 0, out if not fails else "\n".join(fails)


def main() -> int:
    themes = load_themes()
    rows: list[tuple[str, str, str, str]] = []
    failed_outputs: list[tuple[str, str]] = []

    for t in themes:
        slug = t["theme"]
        name = t.get("name", slug)
        module = SELFCHECKS.get(slug)
        if not module:
            rows.append((name, "FAIL", "no self-check", slug))
            continue
        try:
            ok, passed, total, out = run_one(module)
        except subprocess.TimeoutExpired:
            rows.append((name, "FAIL", "timeout", slug))
            continue
        if total:
            counts = f"{passed}/{total}"
        else:
            counts = "error"
        rows.append((name, "PASS" if ok else "FAIL", counts, slug))
        if not ok:
            failed_outputs.append((name, out))

    w = max(len(r[0]) for r in rows + [("Theme", "", "", "")])
    print(f"{'Theme':<{w}}  {'Status':<6}  Checks")
    print(f"{'-' * w}  {'-' * 6}  {'-' * 6}")
    for name, status, counts, slug in rows:
        print(f"{name:<{w}}  {status:<6}  {counts}")

    if failed_outputs:
        print("")
        for name, out in failed_outputs:
            print(f"--- {name} failing checks ---")
            print(out.strip()[-2000:])
        print("")
        print(f"CHECK-ALL FAILED: {len(failed_outputs)} of {len(rows)} themes failed.")
        return 1

    print("")
    print(f"CHECK-ALL PASSED: {len(rows)} of {len(rows)} themes passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
