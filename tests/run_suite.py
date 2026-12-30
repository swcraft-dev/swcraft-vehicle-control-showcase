"""Run the suite as ``python -m unittest discover -s tests -v`` does, then count and name every skip.

The last lines are ``skipped: N`` and one line per skip, the test's id and its reason, so a
skip is never lost among the passing tests. Exit 1 on a failure or an error, and with
``--no-skips`` on any skip too, except one whose test id starts with an ``--allow-skip``
prefix, which is still counted and listed. Not a test file, so discovery does not load it.

Usage::

    python tests/run_suite.py [--no-skips [--allow-skip PREFIX ...]]
"""

from __future__ import annotations

import argparse
import sys
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent


def skip_lines(result: unittest.TestResult) -> list[str]:
    """Return the count line and one line per skip of *result*."""
    return [f"skipped: {len(result.skipped)}", *(f"  {test.id()}: {reason}" for test, reason in result.skipped)]


def main(argv: list[str] | None = None, *, start: Path = TESTS) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-skips", action="store_true", help="fail when any test skips")
    parser.add_argument(
        "--allow-skip", action="append", default=[], metavar="PREFIX", help="with --no-skips, a test id prefix whose skips pass"
    )
    args = parser.parse_args(argv)
    suite = unittest.TestLoader().discover(str(start), top_level_dir=str(start))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    lines = skip_lines(result)
    print("\n".join(lines), file=sys.stderr)
    if not result.wasSuccessful():
        return 1
    refused = [test for test, _ in result.skipped if not test.id().startswith(tuple(args.allow_skip))]
    if args.no_skips and refused:
        print(f"--no-skips: {len(refused)} skipped outside --allow-skip, so the run fails", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
