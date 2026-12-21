"""Regression tests for the portfolio test driver (no external processes)."""
import contextlib
import io
import subprocess
import unittest
from unittest.mock import patch

import verify


class VerifyTests(unittest.TestCase):
    def invoke(self, args, runner):
        with patch.object(verify.subprocess, "run", runner):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    status = verify.main(args)
        return status, out.getvalue(), err.getvalue()

    def test_default_runs_all_seven_commands(self):
        with patch("verify.subprocess.run") as runner:
            status, out, _ = self.invoke([], runner)
            self.assertEqual(status, 0)
            self.assertEqual(runner.call_count, 7)
            self.assertIn("All 6 selected", out)

    def test_selected_edition_runs_both_me_tuber_checks_only(self):
        with patch("verify.subprocess.run") as runner:
            status, _, _ = self.invoke(["--edition", "metuber"], runner)
            self.assertEqual(status, 0)
            self.assertEqual(runner.call_count, 2)
            for call in runner.call_args_list:
                self.assertEqual(call.kwargs["cwd"], verify.ROOT / "metuber")
                self.assertTrue(call.kwargs["check"])
                self.assertEqual(call.kwargs["env"]["PYTHONDONTWRITEBYTECODE"], "1")

    def test_duplicate_selection_runs_once(self):
        with patch("verify.subprocess.run") as runner:
            status, _, _ = self.invoke(["--edition", "swarmoffice", "--edition",
                                         "swarmoffice"], runner)
            self.assertEqual(status, 0)
            runner.assert_called_once()

    def test_list_runs_nothing(self):
        with patch("verify.subprocess.run") as runner:
            status, out, _ = self.invoke(["--list"], runner)
            self.assertEqual(status, 0)
            self.assertEqual(out.splitlines(), list(verify.COMMANDS))
            runner.assert_not_called()

    def test_failure_stops_suite(self):
        with patch("verify.subprocess.run", side_effect=subprocess.CalledProcessError(3, ["test"])) as runner:
            status, out, err = self.invoke([], runner)
            self.assertEqual(status, 1)
            runner.assert_called_once()
            self.assertNotIn("test suites passed", out)
            self.assertIn("exit 3", err)

    def test_missing_executable_is_failure(self):
        with patch("verify.subprocess.run", side_effect=FileNotFoundError("node")) as runner:
            status, out, err = self.invoke(["--edition", "metuber"], runner)
            self.assertEqual(status, 1)
            runner.assert_called_once()
            self.assertIn("missing executable", err)
            self.assertNotIn("test suites passed", out)

    def test_invalid_selection_stops_before_execution(self):
        with patch("verify.subprocess.run") as runner, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                verify.main(["--edition", "unknown"])
            self.assertEqual(caught.exception.code, 2)
            runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
