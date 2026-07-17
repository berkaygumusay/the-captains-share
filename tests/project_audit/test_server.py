from __future__ import annotations

import json
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
import subprocess
from pathlib import Path
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.actions import ActionRunner, OpenFileResult
from tools.project_audit.server import create_server


class AuditServerTests(TemporaryRepositoryTestCase):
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
            "LINK-001,work,M0W3-01,decisions,DEC-001,authorized_by\n"
            "LINK-002,work,M0W3-01,test,tests/test_sample.py,verified_by\n",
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
        self.runner = ActionRunner(
            self.repo,
            action_specs={
                "tests": [sys.executable, "-c", "print('tests passed')"],
                "week2-verifier": [sys.executable, "-c", "print('verified')"],
            },
        )
        self.server = create_server(
            self.repo,
            port=0,
            action_runner=self.runner,
            file_opener=lambda path: OpenFileResult("opened", path),
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        super().tearDown()

    def request(self, path: str, *, method: str = "GET", body=None, content_type="application/json"):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            request.add_header("Content-Type", content_type)
        try:
            response = urllib.request.urlopen(request, timeout=3)
        except urllib.error.HTTPError as error:
            response = error
        raw = response.read()
        parsed = json.loads(raw) if response.headers.get_content_type() == "application/json" else raw.decode("utf-8")
        return response.status, response.headers, parsed

    def test_static_root_and_overview_load(self) -> None:
        status, headers, text = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn("Proje Kontrol Masası", text)
        status, headers, payload = self.request("/api/overview")
        self.assertEqual(status, 200)
        self.assertTrue(payload["ok"])
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers.get_content_charset(), "utf-8")

    def test_read_routes_and_unknown_route(self) -> None:
        for path in (
            "/api/files?query=plan",
            "/api/file?path=docs%2Fplan.md",
            "/api/fixtures",
            "/api/records?kind=decisions",
            "/api/git/status",
            "/api/git/log?limit=2",
            "/api/git/diff?path=docs%2Fplan.md",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 200)
        status, _, payload = self.request("/api/nope")
        self.assertEqual(status, 404)
        self.assertEqual(payload["error"]["code"], "ROUTE_NOT_FOUND")

    def test_git_log_rejects_non_numeric_limit_with_stable_code(self) -> None:
        status, _, payload = self.request("/api/git/log?limit=not-a-number")
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"]["code"], "GIT_LOG_LIMIT_INVALID")

    def test_new_routes_have_one_standard_envelope(self) -> None:
        for path in (
            "/api/capabilities",
            "/api/snapshot",
            "/api/meeting-brief",
            "/api/project-map",
            "/api/search?query=M0W3",
        ):
            with self.subTest(path=path):
                status, _, payload = self.request(path)
                self.assertEqual(status, 200)
                self.assertEqual(
                    set(payload),
                    {"ok", "generated_at", "snapshot_id", "data", "warnings"},
                )
                self.assertRegex(payload["snapshot_id"], r"^[0-9a-f]{24}$")
                if path.startswith("/api/search"):
                    self.assertIsInstance(payload["data"], list)

    def test_project_routes_have_stable_busy_and_response_too_large_errors(self) -> None:
        slots = self.server.project_read_slots
        acquired = [slots.acquire(blocking=False) for _ in range(self.server.max_project_reads)]
        try:
            status, _, payload = self.request("/api/snapshot")
            self.assertEqual((status, payload["error"]["code"]), (503, "PROJECT_STATE_BUSY"))
            status, _, payload = self.request("/api/files")
            self.assertEqual((status, payload["error"]["code"]), (503, "PROJECT_STATE_BUSY"))
        finally:
            for held in acquired:
                if held:
                    slots.release()
        with patch("tools.project_audit.server.MAX_PROJECT_RESPONSE_BYTES", 128):
            status, _, payload = self.request("/api/snapshot")
        self.assertEqual((status, payload["error"]["code"]), (413, "RESPONSE_TOO_LARGE"))
        with patch("tools.project_audit.server.MAX_PROJECT_RESPONSE_BYTES", 128):
            status, _, payload = self.request("/api/files")
        self.assertEqual((status, payload["error"]["code"]), (413, "RESPONSE_TOO_LARGE"))

    def test_partial_search_keeps_list_data_and_propagates_warnings(self) -> None:
        (self.repo / "docs" / "production" / "scope-register.csv").unlink()
        status, _, payload = self.request("/api/search?query=M0W3")
        self.assertEqual(status, 200)
        self.assertIsInstance(payload["data"], list)
        self.assertTrue(payload["data"])
        self.assertTrue(payload["warnings"])

    def test_new_read_routes_validate_queries_and_do_not_mutate(self) -> None:
        before = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        status, _, payload = self.request("/api/search?query=" + "x" * 257)
        self.assertEqual((status, payload["error"]["code"]), (400, "SEARCH_QUERY_TOO_LONG"))
        status, _, payload = self.request("/api/project-map?path=..%2Fsecret")
        self.assertEqual((status, payload["error"]["code"]), (400, "QUERY_PARAMETER_UNKNOWN"))
        after = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertEqual(after, before)

    def test_bad_parameters_have_stable_errors(self) -> None:
        status, _, payload = self.request("/api/records?kind=secrets")
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"]["code"], "RECORD_KIND_NOT_ALLOWED")
        status, _, payload = self.request("/api/file?path=..%2Fsecret")
        self.assertEqual(status, 400)
        self.assertIn(payload["error"]["code"], {"FILE_NOT_FOUND", "PATH_OUTSIDE_REPOSITORY"})

    def test_action_start_and_poll(self) -> None:
        status, _, payload = self.request("/api/actions", method="POST", body={"action": "tests"})
        self.assertEqual(status, 202)
        run_id = payload["data"]["run_id"]
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            _, _, polled = self.request(f"/api/actions/{run_id}")
            if polled["data"]["state"] != "running":
                break
            time.sleep(0.01)
        self.assertEqual(polled["data"]["state"], "passed")

    def test_post_contract_rejects_unknown_fields_media_type_and_action(self) -> None:
        cases = (
            ({"action": "tests", "command": "rm"}, "application/json", "REQUEST_FIELDS_INVALID"),
            ({"action": "tests"}, "text/plain", "CONTENT_TYPE_INVALID"),
            ({"action": "shell"}, "application/json", "ACTION_NOT_ALLOWED"),
        )
        for body, media_type, code in cases:
            with self.subTest(code=code):
                status, _, payload = self.request("/api/actions", method="POST", body=body, content_type=media_type)
                self.assertEqual(status, 400)
                self.assertEqual(payload["error"]["code"], code)

    def test_open_file_has_exact_contract(self) -> None:
        status, _, payload = self.request("/api/open-file", method="POST", body={"path": "docs/plan.md"})
        self.assertEqual(status, 200)
        self.assertEqual(payload["data"]["state"], "opened")
        status, _, payload = self.request(
            "/api/open-file", method="POST", body={"path": "docs/plan.md", "extra": True}
        )
        self.assertEqual((status, payload["error"]["code"]), (400, "REQUEST_FIELDS_INVALID"))

    def test_read_endpoints_do_not_change_repository_status(self) -> None:
        before = subprocess.run(
            ["git", "status", "--porcelain"], cwd=self.repo, check=True, capture_output=True, text=True
        ).stdout
        for path in (
            "/api/overview",
            "/api/files",
            "/api/file?path=docs%2Fplan.md",
            "/api/fixtures",
            "/api/git/status",
            "/api/git/log",
            "/api/git/diff",
        ):
            self.assertEqual(self.request(path)[0], 200)
        after = subprocess.run(
            ["git", "status", "--porcelain"], cwd=self.repo, check=True, capture_output=True, text=True
        ).stdout
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
