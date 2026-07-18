from __future__ import annotations

import json
import os
import selectors
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.jobs import MAX_JOB_HISTORY_BYTES, UNAVAILABLE_SNAPSHOT_ID, JobError, JobRunner, JobSpec
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.project_state import ProjectStateBuilder
from tools.project_audit.resource_store import ResourceStore


class JobRunnerTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        production = self.repo / "docs" / "production"
        production.mkdir()
        (production / "dependency-register.csv").write_text(
            "work_id,deliverable,owner,reviewer,depends_on,blocks,milestone,estimated_person_days,status,cut_fallback\n"
            "M0W3-01,Command center,Berkay,QA,none,none,M0,1.0,planned,Cut it\n",
            encoding="utf-8",
        )
        (production / "decision-log.csv").write_text(
            "decision_id,status,category,title,decision,rule_class,owner,reviewer,source_artifact,approved_at,changes_decision_id\n"
            "DEC-001,accepted,product,Read plane,Expose state,[P],Berkay,QA,docs/plan.md,2026-07-17,\n",
            encoding="utf-8",
        )
        (production / "scope-register.csv").write_text(
            "scope_id,status,item,release,reason,replacement_required,owner,reviewer,decision_id\n"
            "SCOPE-001,keep,Read plane,1.0,Approved,no,Berkay,QA,DEC-001\n",
            encoding="utf-8",
        )
        (production / "project-link-register.csv").write_text(
            "link_id,source_kind,source_id,target_kind,target_id,relation\n"
            "LINK-001,work,M0W3-01,decisions,DEC-001,authorized_by\n",
            encoding="utf-8",
        )
        research = self.repo / "docs" / "research"
        research.mkdir()
        (research / "research-register.csv").write_text(
            "research_id,question,source_url,source_type,published_or_updated,accessed_at,finding,product_implication,owner,reviewer,status,decision_id\n"
            "RES-001,Why?,https://example.test,primary,2026-07-17,2026-07-17,Bound reads,Use it,Berkay,QA,accepted,DEC-001\n",
            encoding="utf-8",
        )
        (production / "project-command-center.json").write_text(
            '{"schema_version":1,"risks":[],"actions":[],"meeting_notes":[],"archive":[]}\n',
            encoding="utf-8",
        )
        self.history_path = production / "project-command-job-history.json"
        self.history_path.write_text("[]\n", encoding="utf-8")
        paths = RepositoryPaths(self.repo)
        registry = default_authority_registry()
        self.state = ProjectStateBuilder(paths, registry, ResourceStore(paths, registry))

    def spec(
        self,
        job_id: str,
        code: str,
        *,
        timeout: float = 2,
        output_limit: int = 128,
        concurrency_class: str = "verification",
    ) -> JobSpec:
        return JobSpec(
            job_id=job_id,
            title=job_id,
            argv=(sys.executable, "-c", code),
            timeout_seconds=timeout,
            output_limit=output_limit,
            concurrency_class=concurrency_class,
            read_only=True,
        )

    def runner(self, *specs: JobSpec) -> JobRunner:
        return JobRunner(
            self.repo,
            self.state,
            history_path=self.history_path,
            specs={spec.job_id: spec for spec in specs},
        )

    def wait(self, runner: JobRunner, run_id: str, timeout: float = 4):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            run = runner.get(run_id)
            if run.state != "running":
                return run
            time.sleep(0.01)
        self.fail("job did not reach terminal state")

    def wait_until(self, predicate, timeout: float = 2) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.01)
        self.fail("condition was not reached")

    def test_default_specs_are_exact_shell_free_and_read_only(self) -> None:
        runner = JobRunner(self.repo, self.state, history_path=self.history_path, python_executable="/python")
        tests = runner.spec("tests")
        verifier = runner.spec("week2-verifier")
        self.assertEqual(tests.argv, ("/python", "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"))
        self.assertEqual(verifier.argv, ("/python", "tools/verify_m0_week2.py"))
        self.assertTrue(tests.read_only)
        self.assertEqual(tests.concurrency_class, verifier.concurrency_class)
        with self.assertRaisesRegex(JobError, "JOB_NOT_ALLOWED"):
            runner.start("shell")

    def test_running_job_exposes_utf8_safe_bounded_partial_output(self) -> None:
        runner = self.runner(self.spec("stream", "import sys,time; print('başladı', flush=True); time.sleep(.3); print('bitti')", output_limit=12))
        run = runner.start("stream")
        self.wait_until(lambda: bool(runner.get(run.run_id).output))
        running = runner.get(run.run_id)
        self.assertEqual(running.state, "running")
        self.assertLessEqual(len(running.output.encode("utf-8")), 12)
        self.assertNotIn("\ufffd", running.output)
        finished = self.wait(runner, run.run_id)
        self.assertEqual(finished.state, "passed")

    def test_environment_is_bounded_and_does_not_inherit_secrets(self) -> None:
        os.environ["PROJECT_AUDIT_SECRET_TEST"] = "must-not-leak"
        try:
            runner = self.runner(self.spec("env", "import os; print(os.getenv('PROJECT_AUDIT_SECRET_TEST', 'absent')); print(os.getcwd())"))
            run = self.wait(runner, runner.start("env").run_id)
        finally:
            os.environ.pop("PROJECT_AUDIT_SECRET_TEST", None)
        self.assertEqual(run.state, "passed")
        self.assertIn("absent", run.output)
        self.assertIn(str(self.repo), run.output)
        self.assertNotIn("must-not-leak", run.output)
        self.assertEqual(JobRunner._bounded_environment(self.spec("env2", "pass"))["PYTHONDONTWRITEBYTECODE"], "1")

    def test_cancel_terminates_process_group_and_clears_active_state(self) -> None:
        marker = self.repo / "descendant-finished"
        code = (
            "import subprocess,sys,time; "
            f"subprocess.Popen([sys.executable,'-c',\"import time,pathlib; time.sleep(1); pathlib.Path({str(marker)!r}).write_text('bad')\"]); "
            "print('running', flush=True); time.sleep(10)"
        )
        runner = self.runner(self.spec("slow", code, timeout=20))
        run = runner.start("slow")
        self.wait_until(lambda: bool(runner.get(run.run_id).output))
        canceled = runner.cancel(run.run_id)
        self.assertEqual(canceled.state, "canceled")
        second = runner.start("slow")
        runner.cancel(second.run_id)
        time.sleep(1.1)
        self.assertFalse(marker.exists())

    def test_cancel_kills_term_ignoring_descendant_after_leader_exits(self) -> None:
        marker = self.repo / "term-ignored-descendant"
        child = (
            "import pathlib,signal,time; "
            "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
            f"time.sleep(1.3); pathlib.Path({str(marker)!r}).write_text('escaped')"
        )
        parent = (
            "import subprocess,sys,time; "
            f"subprocess.Popen([sys.executable,'-c',{child!r}]); "
            "print('ready',flush=True); time.sleep(10)"
        )
        runner = self.runner(self.spec("tree", parent, timeout=20))
        run = runner.start("tree")
        self.wait_until(lambda: "ready" in runner.get(run.run_id).output)
        self.assertEqual(runner.cancel(run.run_id).state, "canceled")
        time.sleep(1.5)
        self.assertFalse(marker.exists())

    def test_timeout_terminates_group_and_releases_concurrency_class(self) -> None:
        runner = self.runner(self.spec("timeout", "import time; time.sleep(10)", timeout=.05))
        timed_out = self.wait(runner, runner.start("timeout").run_id)
        self.assertEqual(timed_out.state, "timed_out")
        self.assertIsNotNone(runner.start("timeout").run_id)

    def test_concurrency_is_enforced_per_declared_class(self) -> None:
        runner = self.runner(
            self.spec("verify-a", "import time; time.sleep(3)", concurrency_class="verification"),
            self.spec("verify-b", "import time; time.sleep(3)", concurrency_class="verification"),
            self.spec("inspect", "print('ok')", concurrency_class="inspection"),
        )
        first = runner.start("verify-a")
        with self.assertRaisesRegex(JobError, "JOB_ALREADY_RUNNING"):
            runner.start("verify-b")
        inspected = self.wait(runner, runner.start("inspect").run_id)
        self.assertEqual(inspected.state, "passed")
        runner.cancel(first.run_id)

    def test_rejected_concurrent_start_does_not_capture_project_state(self) -> None:
        runner = self.runner(self.spec("slow", "import time; time.sleep(3)"))
        first = runner.start("slow")
        with patch.object(self.state, "capture", wraps=self.state.capture) as capture:
            with self.assertRaisesRegex(JobError, "JOB_ALREADY_RUNNING"):
                runner.start("slow")
        self.assertEqual(capture.call_count, 0)
        runner.cancel(first.run_id)

    def test_job_records_start_snapshot_hashes_and_becomes_stale(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        expected = self.state.capture()
        completed = self.wait(runner, runner.start("tests").run_id)
        self.assertEqual(completed.snapshot_id, expected.snapshot_id)
        self.assertTrue(completed.source_hashes)
        self.assertFalse(completed.stale)
        with (self.repo / "docs" / "production" / "dependency-register.csv").open("a", encoding="utf-8") as handle:
            handle.write("M0W3-99,Changed,Berkay,QA,none,none,M0,1.0,planned,Cut it\n")
        self.assertTrue(runner.get(completed.run_id).stale)

    def test_code_and_test_inputs_are_hashed_but_server_history_is_excluded(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        completed = self.wait(runner, runner.start("tests").run_id)
        self.assertFalse(runner.get(completed.run_id).stale)
        self.history_path.write_text(self.history_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
        self.assertFalse(runner.get(completed.run_id).stale)
        test_file = self.repo / "tests" / "test_sample.py"
        test_file.write_text(test_file.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
        self.assertTrue(runner.get(completed.run_id).stale)

    def test_run_records_end_provenance_and_changed_inputs_are_not_last_known_good(self) -> None:
        changing = self.repo / "tests" / "test_sample.py"
        runner = self.runner(self.spec("observe", "import time; print('ready',flush=True); time.sleep(.4)"))
        run = runner.start("observe")
        self.wait_until(lambda: "ready" in runner.get(run.run_id).output)
        changing.write_text(changing.read_text(encoding="utf-8") + "\n# during run\n", encoding="utf-8")
        completed = self.wait(runner, run.run_id)
        self.assertEqual(completed.state, "passed")
        self.assertTrue(completed.finished_source_hashes)
        self.assertTrue(completed.finished_snapshot_id)
        self.assertTrue(completed.source_changed_during_run)
        self.assertIsNone(runner.last_known_good("observe"))

    def test_terminal_detail_preserves_persisted_evidence_when_provenance_is_unavailable(self) -> None:
        runner = self.runner(self.spec("tests", "print('persisted evidence')"))
        completed = self.wait(runner, runner.start("tests").run_id)
        with patch.object(runner.project_state, "capture", side_effect=RuntimeError("offline")):
            snapshot_id, degraded = runner.get_with_snapshot(completed.run_id)
        self.assertEqual(snapshot_id, UNAVAILABLE_SNAPSHOT_ID)
        self.assertTrue(degraded.stale)
        self.assertEqual(degraded.state, "passed")
        self.assertIn("persisted evidence", degraded.output)

    def test_history_survives_restart_and_running_records_become_interrupted(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        completed = self.wait(runner, runner.start("tests").run_id)
        runner.shutdown()
        restarted = self.runner(self.spec("tests", "print('ok')"))
        self.assertEqual(restarted.get(completed.run_id).state, "passed")
        payload = json.loads(self.history_path.read_text(encoding="utf-8"))
        running = dict(payload[-1])
        running.update({
            "run_id": "JOB-interrupted",
            "state": "running",
            "finished_at": None,
            "duration_seconds": None,
            "returncode": None,
            "finished_snapshot_id": None,
            "finished_source_hashes": None,
            "source_changed_during_run": False,
        })
        restarted.shutdown()
        self.history_path.write_text(json.dumps([running]) + "\n", encoding="utf-8")
        recovered = self.runner(self.spec("tests", "print('ok')"))
        interrupted = recovered.get("JOB-interrupted")
        self.assertEqual(interrupted.state, "interrupted")
        self.assertIsNotNone(interrupted.finished_at)

    def test_history_is_canonical_strict_bounded_and_fail_closed(self) -> None:
        outside = self.repo.parent / f"{self.repo.name}-outside-jobs.json"
        outside.write_text("[]\n", encoding="utf-8")
        self.history_path.unlink()
        self.history_path.symlink_to(outside)
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_PATH_INVALID"):
            self.runner(self.spec("tests", "print('ok')"))
        self.history_path.unlink()
        self.history_path.write_text('{"not":"a-list"}\n', encoding="utf-8")
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_INVALID"):
            self.runner(self.spec("tests", "print('ok')"))
        self.history_path.write_text("[{}]\n", encoding="utf-8")
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_INVALID"):
            self.runner(self.spec("tests", "print('ok')"))
        self.history_path.write_bytes(b" " * (MAX_JOB_HISTORY_BYTES + 1))
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_TOO_LARGE"):
            self.runner(self.spec("tests", "print('ok')"))
        outside.unlink()

    def test_duplicate_persisted_run_ids_fail_closed(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        completed = self.wait(runner, runner.start("tests").run_id)
        record = completed.to_history_dict()
        runner.shutdown()
        self.history_path.write_text(json.dumps([record, record]) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_INVALID"):
            self.runner(self.spec("tests", "print('ok')"))

    def test_invalid_utf8_is_replaced_without_exceeding_output_cap(self) -> None:
        runner = self.runner(self.spec("invalid", "import sys; sys.stdout.buffer.write(b'\\xff' * 10 + b'TAIL')", output_limit=8))
        completed = self.wait(runner, runner.start("invalid").run_id)
        self.assertEqual(completed.state, "passed")
        self.assertIn("\ufffd", completed.output)
        self.assertTrue(completed.output.endswith("TAIL"))
        self.assertLessEqual(len(completed.output.encode("utf-8")), 8)

    def test_external_history_change_blocks_atomic_persistence(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        real_replace = runner._replace_history

        def race(payload, before, signature, mode):
            self.history_path.write_text("[] \n", encoding="utf-8")
            return real_replace(payload, before, signature, mode)

        with patch.object(runner, "_replace_history", side_effect=race):
            with self.assertRaisesRegex(JobError, "JOB_HISTORY_WRITE_FAILED"):
                runner.start("tests")

    def test_history_owner_is_process_lifetime_and_second_process_cannot_interrupt_it(self) -> None:
        root = Path(__file__).resolve().parents[2]
        script = """
import sys
from pathlib import Path
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.jobs import JobRunner, JobSpec
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.project_state import ProjectStateBuilder
from tools.project_audit.resource_store import ResourceStore
repo=Path(sys.argv[1]); paths=RepositoryPaths(repo); registry=default_authority_registry()
state=ProjectStateBuilder(paths,registry,ResourceStore(paths,registry))
runner=JobRunner(repo,state,history_path=Path(sys.argv[2]),specs={"slow":JobSpec("slow","Slow",(sys.executable,"-c","import time; time.sleep(30)"),40,1024,"verification",True)})
run=runner.start("slow"); print(run.run_id,flush=True); sys.stdin.readline(); runner.shutdown()
"""
        process = subprocess.Popen(
            [sys.executable, "-c", script, str(self.repo), str(self.history_path)],
            cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            selector = selectors.DefaultSelector()
            selector.register(process.stdout, selectors.EVENT_READ)
            ready = selector.select(timeout=6)
            selector.close()
            if not ready:
                process.kill()
                process.wait(timeout=2)
                self.fail(f"job owner did not start: {process.stderr.read()}")
            run_id = process.stdout.readline().strip()
            self.assertRegex(run_id, r"^JOB-")
            with self.assertRaisesRegex(JobError, "JOB_HISTORY_BUSY"):
                self.runner(self.spec("slow", "print('must not run')"))
            persisted = json.loads(self.history_path.read_text(encoding="utf-8"))
            self.assertEqual(persisted[-1]["state"], "running")
            self.assertEqual(persisted[-1]["run_id"], run_id)
        finally:
            if process.stdin:
                process.stdin.write("stop\n"); process.stdin.flush()
            process.wait(timeout=8)
            if process.returncode != 0:
                self.fail(process.stderr.read())
            for stream in (process.stdin, process.stdout, process.stderr):
                if stream:
                    stream.close()
        reopened = self.runner(self.spec("slow", "print('ok')"))
        self.assertEqual(reopened.get(run_id).state, "canceled")

    def test_parent_symlink_swap_fails_closed_without_external_write(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        production = self.history_path.parent
        held = production.with_name("production-held")
        outside = self.repo.parent / f"{self.repo.name}-outside-history"
        outside.mkdir()
        external_history = outside / self.history_path.name
        external_history.write_text("sentinel\n", encoding="utf-8")
        production.rename(held)
        production.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(JobError, "JOB_HISTORY_PATH_CHANGED"):
            runner._persist_locked()
        self.assertEqual(external_history.read_text(encoding="utf-8"), "sentinel\n")
        runner.shutdown()

    def test_terminal_persistence_failure_blocks_new_jobs_but_clears_active_state(self) -> None:
        runner = self.runner(self.spec("tests", "print('ok')"))
        real_persist = runner._persist_locked
        calls = 0

        def fail_terminal():
            nonlocal calls
            calls += 1
            if calls >= 2:
                raise JobError("JOB_HISTORY_WRITE_FAILED")
            return real_persist()

        with patch.object(runner, "_persist_locked", side_effect=fail_terminal):
            run = self.wait(runner, runner.start("tests").run_id)
            self.assertEqual(run.state, "failed")
            with self.assertRaisesRegex(JobError, "JOB_PLANE_RECOVERY_REQUIRED"):
                runner.start("tests")

    def test_shutdown_cancels_all_active_process_groups(self) -> None:
        runner = self.runner(
            self.spec("a", "import time; time.sleep(10)", concurrency_class="a"),
            self.spec("b", "import time; time.sleep(10)", concurrency_class="b"),
        )
        first = runner.start("a")
        second = runner.start("b")
        runner.shutdown()
        self.assertEqual(runner.get(first.run_id).state, "canceled")
        self.assertEqual(runner.get(second.run_id).state, "canceled")

    def test_concurrent_terminal_persistence_keeps_every_run_and_valid_json(self) -> None:
        runner = self.runner(
            self.spec("a", "print('a')", concurrency_class="a"),
            self.spec("b", "print('b')", concurrency_class="b"),
        )
        first = runner.start("a")
        second = runner.start("b")
        self.wait(runner, first.run_id)
        self.wait(runner, second.run_id)
        persisted = json.loads(self.history_path.read_text(encoding="utf-8"))
        self.assertEqual({record["run_id"] for record in persisted}, {first.run_id, second.run_id})
        self.assertLessEqual(len(persisted), 200)
