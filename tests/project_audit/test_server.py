from __future__ import annotations

import json
import http.client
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
from tools.project_audit.actions import OpenFileResult
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.jobs import JobError, JobRunner, JobSpec
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.project_state import ProjectStateBuilder
from tools.project_audit.resource_store import ResourceStore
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
        (production / "project-command-job-history.json").write_text("[]\n", encoding="utf-8")
        paths = RepositoryPaths(self.repo)
        registry = default_authority_registry()
        state = ProjectStateBuilder(paths, registry, ResourceStore(paths, registry))
        self.jobs = JobRunner(
            self.repo,
            state,
            history_path=production / "project-command-job-history.json",
            specs={
                "tests": JobSpec("tests", "Test paketi", (sys.executable, "-c", "print('tests passed')"), 5, 1024, "verification", True),
                "week2-verifier": JobSpec("week2-verifier", "Week 2 doğrulayıcısı", (sys.executable, "-c", "print('verified')"), 5, 1024, "verification", True),
                "slow": JobSpec("slow", "Yavaş test", (sys.executable, "-c", "import time; time.sleep(2)"), 5, 1024, "verification", True),
            },
        )
        self.server = create_server(
            self.repo,
            port=0,
            job_runner=self.jobs,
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

    def request(self, path: str, *, method: str = "GET", body=None, content_type="application/json", headers=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            request.add_header("Content-Type", content_type)
        for key, value in (headers or {}).items():
            request.add_header(key, value)
        try:
            response = urllib.request.urlopen(request, timeout=3)
        except urllib.error.HTTPError as error:
            response = error
        raw = response.read()
        parsed = json.loads(raw) if response.headers.get_content_type() == "application/json" else raw.decode("utf-8")
        return response.status, response.headers, parsed

    def session_headers(self) -> dict[str, str]:
        status, _, payload = self.request(
            "/api/session", headers={"Sec-Fetch-Site": "same-origin"}
        )
        self.assertEqual(status, 200)
        return {
            "Origin": self.base,
            "X-Project-Session": payload["data"]["capability"],
        }

    def raw_post(self, path: str, headers: list[tuple[str, str]], body: bytes = b""):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        connection.putrequest("POST", path, skip_host=True)
        for key, value in headers:
            connection.putheader(key, value)
        connection.endheaders(body)
        response = connection.getresponse()
        raw = response.read()
        payload = json.loads(raw.decode("utf-8"))
        result = response.status, dict(response.getheaders()), payload
        connection.close()
        return result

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
            for path in ("/api/jobs", "/api/jobs/tests", "/api/job-runs/JOB-missing"):
                status, _, payload = self.request(path)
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

    def test_job_routes_have_bounded_summary_detail_start_and_cancel_contracts(self) -> None:
        status, _, listing = self.request("/api/jobs")
        self.assertEqual(status, 200)
        self.assertEqual(set(listing["data"]), {"specs", "runs", "last_known_good"})
        self.assertTrue(all("output" not in run for run in listing["data"]["runs"]))
        status, _, job = self.request("/api/jobs/tests")
        self.assertEqual(status, 200)
        self.assertEqual(job["data"]["spec"]["job_id"], "tests")
        status, _, payload = self.request("/api/jobs/tests/runs", method="POST", body={}, headers=self.session_headers())
        self.assertEqual(status, 202)
        run_id = payload["data"]["run_id"]
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            _, _, polled = self.request(f"/api/job-runs/{run_id}")
            if polled["data"]["state"] != "running":
                break
            time.sleep(0.01)
        self.assertEqual(polled["data"]["state"], "passed")
        self.assertIn("tests passed", polled["data"]["output"])
        summary = self.request("/api/jobs")[2]["data"]["runs"][0]
        self.assertNotIn("output", summary)
        self.assertEqual(summary["run_id"], run_id)
        status, _, slow = self.request("/api/jobs/slow/runs", method="POST", body={}, headers=self.session_headers())
        self.assertEqual(status, 202)
        status, _, canceled = self.request(f"/api/job-runs/{slow['data']['run_id']}/cancel", method="POST", body={}, headers=self.session_headers())
        self.assertEqual((status, canceled["data"]["state"]), (200, "canceled"))

    def test_job_reads_scan_provenance_once_and_use_project_envelopes(self) -> None:
        with patch.object(self.jobs, "_job_input_hashes", wraps=self.jobs._job_input_hashes) as hashes:
            status, _, listing = self.request("/api/jobs")
            self.assertEqual(status, 200)
            self.assertEqual(hashes.call_count, 1)
        self.assertEqual(set(listing), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
        self.assertRegex(listing["snapshot_id"], r"^[0-9a-f]{24}$")
        with patch.object(self.jobs, "_job_input_hashes", wraps=self.jobs._job_input_hashes) as hashes:
            status, _, detail = self.request("/api/jobs/tests")
            self.assertEqual(status, 200)
            self.assertEqual(hashes.call_count, 1)
        self.assertEqual(set(detail), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
        started = self.request("/api/jobs/tests/runs", method="POST", body={}, headers=self.session_headers())[2]
        self.assertEqual(set(started), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
        run_id = started["data"]["run_id"]
        with patch.object(self.jobs, "_job_input_hashes", wraps=self.jobs._job_input_hashes) as hashes:
            running = self.request(f"/api/job-runs/{run_id}")[2]
            if running["data"]["state"] == "running":
                self.assertEqual(hashes.call_count, 0)

    def test_terminal_job_detail_survives_provenance_failure_with_bounded_warning(self) -> None:
        started = self.request("/api/jobs/tests/runs", method="POST", body={}, headers=self.session_headers())[2]["data"]
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            record = self.jobs.get(started["run_id"])
            if record.state != "running":
                break
            time.sleep(0.01)
        self.assertEqual(record.state, "passed")
        with patch.object(self.jobs.project_state, "capture", side_effect=RuntimeError("offline")):
            status, _, payload = self.request(f"/api/job-runs/{record.run_id}")
        self.assertEqual(status, 200)
        self.assertEqual(set(payload), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
        self.assertTrue(payload["data"]["stale"])
        self.assertEqual(payload["data"]["state"], "passed")
        self.assertIn("tests passed", payload["data"]["output"])
        self.assertEqual(payload["warnings"], [{
            "code": "JOB_PROVENANCE_UNAVAILABLE",
            "message": "Current source provenance is unavailable; persisted job evidence is marked stale.",
        }])

        slow = self.request("/api/jobs/slow/runs", method="POST", body={}, headers=self.session_headers())[2]["data"]
        with patch.object(self.jobs, "_job_input_hashes", wraps=self.jobs._job_input_hashes) as hashes:
            status, _, running = self.request(f"/api/job-runs/{slow['run_id']}")
        self.assertEqual(status, 200)
        self.assertEqual(running["data"]["state"], "running")
        self.assertEqual(running["warnings"], [])
        self.assertEqual(hashes.call_count, 0)
        self.request(f"/api/job-runs/{slow['run_id']}/cancel", method="POST", body={}, headers=self.session_headers())

    def test_legacy_action_execution_routes_are_disabled(self) -> None:
        status, _, payload = self.request("/api/actions", method="POST", body={"action": "tests"}, headers=self.session_headers())
        self.assertEqual((status, payload["error"]["code"]), (404, "ROUTE_NOT_FOUND"))
        status, _, payload = self.request("/api/actions/JOB-missing")
        self.assertEqual((status, payload["error"]["code"]), (404, "ROUTE_NOT_FOUND"))

    def test_job_post_contract_rejects_fields_media_type_ids_and_states(self) -> None:
        cases = (
            ("/api/jobs/tests/runs", {"argv": ["rm"]}, "application/json", 400, "REQUEST_FIELDS_INVALID"),
            ("/api/jobs/tests/runs", {}, "text/plain", 400, "CONTENT_TYPE_INVALID"),
            ("/api/jobs/shell/runs", {}, "application/json", 404, "JOB_NOT_FOUND"),
            ("/api/jobs/bad%2Fid/runs", {}, "application/json", 400, "JOB_ID_INVALID"),
            ("/api/job-runs/bad%2Fid/cancel", {}, "application/json", 400, "JOB_RUN_ID_INVALID"),
        )
        for path, body, media_type, expected_status, code in cases:
            with self.subTest(code=code):
                status, _, payload = self.request(
                    path,
                    method="POST",
                    body=body,
                    content_type=media_type,
                    headers=self.session_headers(),
                )
                self.assertEqual(status, expected_status)
                self.assertEqual(payload["error"]["code"], code)

    def test_job_conflict_missing_and_terminal_cancel_have_stable_statuses(self) -> None:
        headers = self.session_headers()
        first = self.request("/api/jobs/slow/runs", method="POST", body={}, headers=headers)[2]["data"]
        status, _, conflict = self.request("/api/jobs/tests/runs", method="POST", body={}, headers=headers)
        self.assertEqual((status, conflict["error"]["code"]), (409, "JOB_ALREADY_RUNNING"))
        self.request(f"/api/job-runs/{first['run_id']}/cancel", method="POST", body={}, headers=headers)
        status, _, terminal = self.request(f"/api/job-runs/{first['run_id']}/cancel", method="POST", body={}, headers=headers)
        self.assertEqual((status, terminal["error"]["code"]), (409, "JOB_RUN_STATE_INVALID"))
        status, _, missing = self.request("/api/job-runs/JOB-missing")
        self.assertEqual((status, missing["error"]["code"]), (404, "JOB_RUN_NOT_FOUND"))

    def test_job_mutations_validate_host_origin_session_before_body(self) -> None:
        for route in ("/api/jobs/tests/runs", "/api/job-runs/JOB-any/cancel"):
            with self.subTest(route=route, check="host"):
                status, _, payload = self.raw_post(route, [("Host", "evil.example"), ("Content-Length", "999999")])
                self.assertEqual((status, payload["error"]["code"]), (403, "HOST_NOT_ALLOWED"))
            with self.subTest(route=route, check="origin"):
                status, _, payload = self.raw_post(route, [("Host", f"127.0.0.1:{self.server.server_port}"), ("Origin", "https://evil.example"), ("Content-Length", "999999")])
                self.assertEqual((status, payload["error"]["code"]), (403, "ORIGIN_NOT_ALLOWED"))
            with self.subTest(route=route, check="session"):
                status, _, payload = self.raw_post(route, [("Host", f"127.0.0.1:{self.server.server_port}"), ("Origin", self.base), ("X-Project-Session", "wrong"), ("Content-Length", "999999")])
                self.assertEqual((status, payload["error"]["code"]), (403, "SESSION_CAPABILITY_INVALID"))

    def test_job_route_ids_are_validated_before_auth_query_and_oversized_body(self) -> None:
        for route, code in (
            ("/api/jobs/bad%2Fid/runs", "JOB_ID_INVALID"),
            ("/api/job-runs/bad%2Fid/cancel", "JOB_RUN_ID_INVALID"),
        ):
            with self.subTest(route=route):
                status, _, payload = self.raw_post(
                    f"{route}?unknown=1",
                    [("Host", "evil.example"), ("Content-Length", "999999")],
                )
                self.assertEqual((status, payload["error"]["code"]), (400, code))

    def test_open_file_has_exact_contract(self) -> None:
        status, _, payload = self.request("/api/open-file", method="POST", body={"path": "docs/plan.md"}, headers=self.session_headers())
        self.assertEqual(status, 200)
        self.assertEqual(payload["data"]["state"], "opened")
        status, _, payload = self.request(
            "/api/open-file", method="POST", body={"path": "docs/plan.md", "extra": True}, headers=self.session_headers()
        )
        self.assertEqual((status, payload["error"]["code"]), (400, "REQUEST_FIELDS_INVALID"))

    def test_session_is_same_origin_short_lived_and_never_emits_cors(self) -> None:
        status, _, payload = self.request("/api/session")
        self.assertEqual((status, payload["error"]["code"]), (403, "SESSION_REQUEST_NOT_SAME_ORIGIN"))
        status, headers, payload = self.request(
            "/api/session", headers={"Sec-Fetch-Site": "same-origin"}
        )
        self.assertEqual(status, 200)
        self.assertRegex(payload["data"]["capability"], r"^[A-Za-z0-9_-]{32,}$")
        self.assertIn("expires_at", payload["data"])
        self.assertNotIn("Access-Control-Allow-Origin", headers)
        self.server.session_expires_at = 0.0
        status, _, rejected = self.request(
            "/api/commands/prepare",
            method="POST",
            body={},
            headers={"Origin": self.base, "X-Project-Session": payload["data"]["capability"]},
        )
        self.assertEqual((status, rejected["error"]["code"]), (403, "SESSION_CAPABILITY_EXPIRED"))

    def test_every_side_effecting_post_checks_host_origin_session_before_body(self) -> None:
        routes = ("/api/open-file", "/api/commands/prepare")
        for route in routes:
            with self.subTest(route=route, check="host"):
                status, _, payload = self.raw_post(
                    route,
                    [("Host", "evil.example"), ("Content-Length", "999999")],
                )
                self.assertEqual((status, payload["error"]["code"]), (403, "HOST_NOT_ALLOWED"))
            with self.subTest(route=route, check="origin"):
                status, _, payload = self.raw_post(
                    route,
                    [("Host", f"127.0.0.1:{self.server.server_port}"), ("Origin", "https://evil.example"), ("Content-Length", "999999")],
                )
                self.assertEqual((status, payload["error"]["code"]), (403, "ORIGIN_NOT_ALLOWED"))
            with self.subTest(route=route, check="host-origin-pair"):
                status, _, payload = self.raw_post(
                    route,
                    [("Host", f"127.0.0.1:{self.server.server_port}"), ("Origin", f"http://localhost:{self.server.server_port}"), ("Content-Length", "999999")],
                )
                self.assertEqual((status, payload["error"]["code"]), (403, "ORIGIN_NOT_ALLOWED"))
            with self.subTest(route=route, check="session"):
                status, _, payload = self.raw_post(
                    route,
                    [("Host", f"127.0.0.1:{self.server.server_port}"), ("Origin", self.base), ("X-Project-Session", "wrong"), ("Content-Length", "999999")],
                )
                self.assertEqual((status, payload["error"]["code"]), (403, "SESSION_CAPABILITY_INVALID"))

    def test_body_parser_rejects_ambiguous_framing_encoding_charset_and_size(self) -> None:
        session = self.session_headers()
        base_headers = [("Host", f"127.0.0.1:{self.server.server_port}"), *session.items()]
        cases = (
            ([*base_headers, ("Transfer-Encoding", "chunked")], "TRANSFER_ENCODING_NOT_ALLOWED"),
            ([*base_headers, ("Content-Encoding", "gzip"), ("Content-Length", "2")], "CONTENT_ENCODING_NOT_ALLOWED"),
            ([*base_headers, ("Content-Type", "application/json")], "CONTENT_LENGTH_INVALID"),
            ([*base_headers, ("Content-Type", "application/json"), ("Content-Length", "-1")], "CONTENT_LENGTH_INVALID"),
            ([*base_headers, ("Content-Type", "application/json"), ("Content-Length", "nope")], "CONTENT_LENGTH_INVALID"),
            ([*base_headers, ("Content-Type", "application/json"), ("Content-Length", "999999")], "REQUEST_BODY_SIZE_INVALID"),
            ([*base_headers, ("Content-Type", "application/json; charset=iso-8859-1"), ("Content-Length", "2")], "CONTENT_TYPE_INVALID"),
            ([*base_headers, ("Content-Type", "application/json"), ("Content-Length", "2"), ("Content-Length", "2")], "CONTENT_LENGTH_INVALID"),
        )
        for headers, code in cases:
            with self.subTest(code=code):
                status, _, payload = self.raw_post("/api/commands/prepare", headers)
                self.assertEqual(status, 400)
                self.assertEqual(payload["error"]["code"], code)

        duplicate = b'{"changes":{"status":"planned","status":"blocked"}}'
        status, _, payload = self.raw_post(
            "/api/commands/prepare",
            [
                *base_headers,
                ("Content-Type", "application/json"),
                ("Content-Length", str(len(duplicate))),
            ],
            duplicate,
        )
        self.assertEqual((status, payload["error"]["code"]), (400, "REQUEST_JSON_INVALID"))

    def test_command_and_audit_routes_use_standard_envelopes_and_two_phase_restore(self) -> None:
        revision = self.server.command_service.store.revision("work").sha256
        headers = self.session_headers()
        payload = {
            "capability": "work.transition",
            "kind": "work",
            "resource_id": "M0W3-01",
            "expected_revision": revision,
            "changes": {"status": "in_progress"},
        }
        status, _, prepared = self.request("/api/commands/prepare", method="POST", body=payload, headers=headers)
        self.assertEqual(status, 201)
        self.assertEqual(set(prepared), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
        command_id = prepared["data"]["command_id"]
        self.assertEqual(self.request(f"/api/commands/{command_id}")[2]["data"]["state"], "prepared")
        status, _, applied = self.request(f"/api/commands/{command_id}/apply", method="POST", body={}, headers=headers)
        self.assertEqual((status, applied["data"]["state"]), (200, "applied"))
        audit_id = applied["data"]["audit_id"]
        self.assertEqual(self.request(f"/api/audit/{audit_id}")[2]["data"]["state"], "applied")
        self.assertTrue(self.request("/api/audit")[2]["data"])
        before_restore = self.server.command_service.store.get("work", "M0W3-01")["status"]
        status, _, restore = self.request(f"/api/commands/{command_id}/restore", method="POST", body={}, headers=headers)
        self.assertEqual((status, restore["data"]["state"]), (201, "prepared"))
        self.assertEqual(self.server.command_service.store.get("work", "M0W3-01")["status"], before_restore)
        restore_id = restore["data"]["command_id"]
        status, _, restored = self.request(f"/api/commands/{restore_id}/apply", method="POST", body={}, headers=headers)
        self.assertEqual((status, restored["data"]["state"]), (200, "restored"))

    def test_command_routes_reject_queries_unknown_ids_encoded_slashes_and_missing_capability(self) -> None:
        headers = self.session_headers()
        for path, method, body, expected in (
            ("/api/commands/prepare?extra=1", "POST", {}, "QUERY_PARAMETER_UNKNOWN"),
            ("/api/commands/CMD-missing", "GET", None, "COMMAND_NOT_FOUND"),
            ("/api/commands/CMD%2Fevil/apply", "POST", {}, "COMMAND_ID_INVALID"),
            ("/api/audit/AUD%2Fevil", "GET", None, "AUDIT_ID_INVALID"),
        ):
            with self.subTest(path=path):
                status, _, payload = self.request(path, method=method, body=body, headers=headers if method == "POST" else None)
                self.assertIn(status, {400, 404})
                self.assertEqual(payload["error"]["code"], expected)
        status, _, payload = self.request("/api/commands/prepare", method="POST", body={})
        self.assertEqual((status, payload["error"]["code"]), (403, "ORIGIN_NOT_ALLOWED"))

    def test_recovery_required_command_plane_returns_service_unavailable(self) -> None:
        self.server.command_service._blocked = True
        status, _, payload = self.request(
            "/api/commands/prepare",
            method="POST",
            body={},
            headers=self.session_headers(),
        )
        self.assertEqual(
            (status, payload["error"]["code"]),
            (503, "COMMAND_PLANE_RECOVERY_REQUIRED"),
        )

    def test_malformed_job_history_keeps_server_up_and_job_plane_fail_closed(self) -> None:
        history = self.repo / "docs" / "production" / "project-command-job-history.json"
        history.write_text("{malformed", encoding="utf-8")
        recovery_server = create_server(self.repo, port=0)
        thread = threading.Thread(target=recovery_server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{recovery_server.server_port}"
        try:
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(base + "/api/jobs", timeout=3)
            payload = json.loads(raised.exception.read())
            self.assertEqual((raised.exception.code, payload["error"]["code"]), (503, "JOB_HISTORY_RECOVERY_REQUIRED"))
            session_request = urllib.request.Request(base + "/api/session", headers={"Sec-Fetch-Site": "same-origin"})
            session = json.loads(urllib.request.urlopen(session_request, timeout=3).read())["data"]["capability"]
            request = urllib.request.Request(
                base + "/api/jobs/tests/runs", data=b"{}", method="POST",
                headers={"Content-Type": "application/json", "Origin": base, "X-Project-Session": session},
            )
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(request, timeout=3)
            payload = json.loads(raised.exception.read())
            self.assertEqual((raised.exception.code, payload["error"]["code"]), (503, "JOB_HISTORY_RECOVERY_REQUIRED"))
        finally:
            recovery_server.shutdown()
            recovery_server.server_close()
            thread.join(timeout=2)

    def test_job_history_integrity_errors_are_public_recovery_required(self) -> None:
        for internal in (
            "JOB_HISTORY_PATH_CHANGED",
            "JOB_HISTORY_CHANGED",
            "JOB_HISTORY_WRITE_FAILED",
            "JOB_HISTORY_BUSY",
            "JOB_HISTORY_TOO_LARGE",
        ):
            with self.subTest(internal=internal), patch.object(
                self.jobs, "list_runs_with_snapshot", side_effect=JobError(internal)
            ):
                status, _, payload = self.request("/api/jobs")
                self.assertEqual(
                    (status, payload["error"]["code"]),
                    (503, "JOB_HISTORY_RECOVERY_REQUIRED"),
                )

    def test_server_close_always_closes_http_socket_when_job_shutdown_fails(self) -> None:
        with patch.object(self.jobs, "shutdown", side_effect=JobError("JOB_SHUTDOWN_FAILED")), patch(
            "tools.project_audit.server.ThreadingHTTPServer.server_close"
        ) as close_socket:
            with self.assertRaisesRegex(JobError, "JOB_SHUTDOWN_FAILED"):
                self.server.server_close()
        close_socket.assert_called_once_with()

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
