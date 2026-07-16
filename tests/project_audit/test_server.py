from __future__ import annotations

import json
import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
import subprocess

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.actions import ActionRunner, OpenFileResult
from tools.project_audit.server import create_server


class AuditServerTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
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
