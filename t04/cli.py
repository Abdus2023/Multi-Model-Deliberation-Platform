"""Command-line runner for the T04 conformance suite.

Usage:
    python3 -m t04.cli
"""

from __future__ import annotations

from .suite import run_all


def main() -> int:
    overall_ok = True
    for label, results in run_all().items():
        passed = sum(1 for _, ok, _ in results if ok)
        total = len(results)
        print(f"=== {label} ===")
        for name, ok, detail in results:
            print(f"  {'PASS' if ok else 'FAIL'}  {name:<34} {detail}")
        print(f"  -> {passed}/{total}")
        if passed != total:
            overall_ok = False
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
