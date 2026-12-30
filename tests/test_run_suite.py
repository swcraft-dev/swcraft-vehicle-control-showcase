"""The suite runner counts and names every skip, and ``--no-skips`` fails on one not allowed."""

from __future__ import annotations

import contextlib
import io
import itertools
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_suite

#: Each suite's module gets a name of its own: discovery imports by name, once per process.
_NAMES = itertools.count()

PASSING = "class T(unittest.TestCase):\n    def test_passes(self):\n        pass\n"
SKIPPING = "class T(unittest.TestCase):\n    def test_skips(self):\n        self.skipTest('no tool')\n"
SUBTEST_SKIP = (
    "class T(unittest.TestCase):\n    def test_one_subtest_skips(self):\n"
    "        with self.subTest('git'):\n            self.skipTest('no git')\n"
)
CLASS_SKIP = (
    "class T(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        raise unittest.SkipTest('no swcraft')\n"
    "    def test_a(self):\n        pass\n    def test_b(self):\n        pass\n"
)
FAILING = "class T(unittest.TestCase):\n    def test_fails(self):\n        self.fail('red')\n"
ERRING = "class T(unittest.TestCase):\n    def test_errs(self):\n        raise RuntimeError('broken')\n"
UNIMPORTABLE = "import module_that_does_not_exist\n"
#: A class skipped by its decorator, as ``test_verify_workflow`` is where its workflow is absent.
CLASS_DECORATOR_SKIP = "@unittest.skipUnless(False, 'absent')\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n"


class TestTheRunner(unittest.TestCase):
    def run_suite(self, body: str, *argv: str) -> tuple[int, str, str]:
        """Run a suite of one module holding *body*: the exit code, the module's name and the runner's stderr."""
        with tempfile.TemporaryDirectory() as temporary:
            name = f"test_run_suite_case_{next(_NAMES)}"
            Path(temporary, f"{name}.py").write_text(f"import unittest\n\n{body}", encoding="utf-8", newline="\n")
            stderr = io.StringIO()
            try:
                with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
                    code = run_suite.main([arg.replace("{name}", name) for arg in argv], start=Path(temporary))
            finally:
                if temporary in sys.path:
                    sys.path.remove(temporary)
        return code, name, stderr.getvalue()

    def test_a_clean_suite_counts_no_skip(self) -> None:
        code, _, stderr = self.run_suite(PASSING)
        self.assertEqual(0, code)
        self.assertTrue(stderr.endswith("\nskipped: 0\n"), stderr)

    def test_a_skip_is_counted_and_named(self) -> None:
        code, name, stderr = self.run_suite(SKIPPING)
        self.assertEqual(0, code)
        self.assertTrue(stderr.endswith(f"\nskipped: 1\n  {name}.T.test_skips: no tool\n"), stderr)

    def test_a_skip_inside_a_subtest_is_counted(self) -> None:
        code, name, stderr = self.run_suite(SUBTEST_SKIP)
        self.assertEqual(0, code)
        self.assertIn(f"\nskipped: 1\n  {name}.T.test_one_subtest_skips [git]: no git\n", stderr)

    def test_a_skip_in_set_up_class_is_named_once(self) -> None:
        code, name, stderr = self.run_suite(CLASS_SKIP)
        self.assertEqual(0, code)
        self.assertIn(f"\nskipped: 1\n  setUpClass ({name}.T): no swcraft\n", stderr)
        self.assertEqual(1, self.run_suite(CLASS_SKIP, "--no-skips")[0])

    def test_no_skips_fails_on_a_skip(self) -> None:
        self.assertEqual(1, self.run_suite(SKIPPING, "--no-skips")[0])
        self.assertEqual(0, self.run_suite(PASSING, "--no-skips")[0])

    def test_a_failure_fails(self) -> None:
        self.assertEqual(1, self.run_suite(FAILING)[0])

    def test_an_error_fails(self) -> None:
        self.assertEqual(1, self.run_suite(ERRING)[0])

    def test_a_module_that_fails_to_import_fails(self) -> None:
        self.assertEqual(1, self.run_suite(UNIMPORTABLE)[0])

    def test_an_allowed_prefix_lets_its_skips_pass_no_skips(self) -> None:
        code, name, stderr = self.run_suite(CLASS_DECORATOR_SKIP, "--no-skips", "--allow-skip", "{name}.")
        self.assertEqual(0, code)
        self.assertIn(f"\nskipped: 1\n  {name}.T.test_a: absent\n", stderr)
        self.assertEqual(1, self.run_suite(CLASS_DECORATOR_SKIP, "--no-skips", "--allow-skip", "test_other.")[0])


if __name__ == "__main__":
    unittest.main()
