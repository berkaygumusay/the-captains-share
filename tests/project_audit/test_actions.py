from __future__ import annotations

import subprocess
import sys
import time
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.actions import ActionError, ActionRunner, open_file
from tools.project_audit.paths import PathAccessError, RepositoryPaths


class EncodeWorkBudgetString(str):
    def __new__(cls, value: str, remaining_work: list[int]):
        instance = super().__new__(cls, value)
        instance.remaining_work = remaining_work
        return instance

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(key, slice):
            return EncodeWorkBudgetString(value, self.remaining_work)
        return value

    def encode(self, *args, **kwargs):
        self.remaining_work[0] -= len(self)
        if self.remaining_work[0] < 0:
            raise AssertionError("UTF8_DECODE_WORK_NOT_LINEAR")
        return super().encode(*args, **kwargs)


class ReplacementHeavyBytes(bytes):
    def __new__(cls, value: bytes, remaining_work: list[int]):
        instance = super().__new__(cls, value)
        instance.remaining_work = remaining_work
        return instance

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(key, slice):
            return ReplacementHeavyBytes(value, self.remaining_work)
        return value

    def decode(self, *args, **kwargs):
        return EncodeWorkBudgetString(super().decode(*args, **kwargs), self.remaining_work)


class ActionRunnerTests(TemporaryRepositoryTestCase):
    def _wait(self, runner: ActionRunner, run_id: str):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            record = runner.get(run_id)
            if record.state != "running":
                return record
            time.sleep(0.01)
        self.fail("action did not reach a terminal state")

    def test_unknown_action_is_rejected(self) -> None:
        runner = ActionRunner(self.repo)
        with self.assertRaisesRegex(ActionError, "ACTION_NOT_ALLOWED"):
            runner.start("shell")

    def test_success_and_failure_records_are_visible(self) -> None:
        runner = ActionRunner(
            self.repo,
            action_specs={
                "pass": [sys.executable, "-c", "print('all good')"],
                "fail": [sys.executable, "-c", "import sys; print('bad'); sys.exit(3)"],
            },
        )
        passed = self._wait(runner, runner.start("pass").run_id)
        failed = self._wait(runner, runner.start("fail").run_id)
        self.assertEqual((passed.state, passed.returncode), ("passed", 0))
        self.assertIn("all good", passed.output)
        self.assertEqual((failed.state, failed.returncode), ("failed", 3))

    def test_timeout_and_output_cap_are_enforced(self) -> None:
        runner = ActionRunner(
            self.repo,
            timeout_seconds=0.05,
            output_limit=64,
            action_specs={
                "slow": [sys.executable, "-c", "import time; time.sleep(2)"],
                "loud": [sys.executable, "-c", "print('x' * 400)"],
            },
        )
        timed_out = self._wait(runner, runner.start("slow").run_id)
        loud = self._wait(runner, runner.start("loud").run_id)
        self.assertEqual(timed_out.state, "timed_out")
        self.assertTrue(loud.output_truncated)
        self.assertLessEqual(len(loud.output.encode("utf-8")), 64)

    def test_noisy_real_subprocess_capture_keeps_only_bounded_tail(self) -> None:
        runner = ActionRunner(
            self.repo,
            output_limit=64,
            action_specs={
                "noisy": [
                    sys.executable,
                    "-c",
                    "import sys; sys.stdout.buffer.write(b'x' * 2_000_000 + b'TAIL')",
                ]
            },
        )
        with patch.object(
            subprocess.Popen,
            "communicate",
            side_effect=AssertionError("unbounded communicate capture is forbidden"),
        ):
            record = self._wait(runner, runner.start("noisy").run_id)
        self.assertEqual(record.state, "passed")
        self.assertTrue(record.output_truncated)
        self.assertLessEqual(len(record.output.encode("utf-8")), 64)
        self.assertTrue(record.output.endswith("TAIL"))

    def test_descendant_holding_stdout_cannot_block_action_cleanup(self) -> None:
        runner = ActionRunner(
            self.repo,
            timeout_seconds=1,
            action_specs={
                "descendant": [
                    sys.executable,
                    "-c",
                    "import subprocess, sys; "
                    "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(10)']); "
                    "print('parent done')",
                ],
                "quick": [sys.executable, "-c", "print('quick')"],
            },
        )
        record = self._wait(runner, runner.start("descendant").run_id)
        self.assertEqual(record.state, "failed")
        self.assertIn("ACTION_OUTPUT_DRAIN_TIMEOUT", record.output)
        quick = self._wait(runner, runner.start("quick").run_id)
        self.assertEqual(quick.state, "passed")

    def test_multibyte_tail_respects_output_limit_after_decoding(self) -> None:
        runner = ActionRunner(
            self.repo,
            output_limit=5,
            action_specs={
                "unicode": [
                    sys.executable,
                    "-c",
                    "import sys; sys.stdout.buffer.write('ééé'.encode('utf-8'))",
                ]
            },
        )
        record = self._wait(runner, runner.start("unicode").run_id)
        self.assertEqual(record.state, "passed")
        self.assertTrue(record.output_truncated)
        self.assertLessEqual(len(record.output.encode("utf-8")), 5)
        self.assertTrue(record.output.endswith("éé"))

    def test_replacement_trimming_marks_action_output_truncated(self) -> None:
        runner = ActionRunner(
            self.repo,
            output_limit=5,
            action_specs={
                "invalid": [
                    sys.executable,
                    "-c",
                    "import sys; sys.stdout.buffer.write(b'\\xff' * 5)",
                ]
            },
        )
        record = self._wait(runner, runner.start("invalid").run_id)
        self.assertEqual(record.state, "passed")
        self.assertEqual(record.output, "\ufffd")
        self.assertTrue(record.output_truncated)
        self.assertLessEqual(len(record.output.encode("utf-8")), 5)

    def test_replacement_heavy_decode_stays_within_linear_work_budget(self) -> None:
        limit = 8192
        remaining_work = [limit * 4]
        data = ReplacementHeavyBytes(b"\xff" * (limit - 4) + b"TAIL", remaining_work)
        output, decoding_truncated = ActionRunner._decode_bounded_output(data, limit)
        self.assertEqual(output, "\ufffd" * ((limit - 4) // 3) + "TAIL")
        self.assertTrue(decoding_truncated)
        self.assertLessEqual(len(output.encode("utf-8")), limit)
        self.assertGreaterEqual(remaining_work[0], 0)

    def test_only_one_action_runs_concurrently(self) -> None:
        runner = ActionRunner(
            self.repo,
            timeout_seconds=2,
            action_specs={"slow": [sys.executable, "-c", "import time; time.sleep(.3)"]},
        )
        first = runner.start("slow")
        with self.assertRaisesRegex(ActionError, "ACTION_ALREADY_RUNNING"):
            runner.start("slow")
        self._wait(runner, first.run_id)

    def test_default_commands_are_exact_and_shell_free(self) -> None:
        runner = ActionRunner(self.repo, python_executable="/python")
        self.assertEqual(
            runner.command_for("tests"),
            ["/python", "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
        )
        self.assertEqual(runner.command_for("week2-verifier"), ["/python", "tools/verify_m0_week2.py"])

    def test_unexpected_action_failure_clears_active_run(self) -> None:
        runner = ActionRunner(self.repo, action_specs={"bad": [sys.executable, "-c", "print('ok')"]})
        runner._execute_process = lambda command: (_ for _ in ()).throw(UnicodeError("decode"))
        failed = self._wait(runner, runner.start("bad").run_id)
        self.assertEqual(failed.state, "failed")
        self.assertIsNotNone(runner.start("bad").run_id)


class OpenFileTests(TemporaryRepositoryTestCase):
    def test_valid_file_uses_injected_opener(self) -> None:
        opened = []
        result = open_file("docs/plan.md", RepositoryPaths(self.repo), opener=lambda path: opened.append(path))
        self.assertEqual(result.state, "opened")
        self.assertEqual(opened, [(self.repo / "docs" / "plan.md").resolve()])

    def test_invalid_path_is_rejected_before_opener(self) -> None:
        opened = []
        with self.assertRaises(PathAccessError):
            open_file("../secret.md", RepositoryPaths(self.repo), opener=lambda path: opened.append(path))
        self.assertEqual(opened, [])
