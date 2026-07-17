from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "tools" / "project_audit" / "static"
STATE_MODULE = (STATIC / "state.js").as_uri()


class BrowserContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        bundled = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/bin/node")
        cls.node = os.environ.get("PROJECT_AUDIT_NODE") or shutil.which("node")
        if not cls.node and bundled.is_file():
            cls.node = str(bundled)
        if not cls.node:
            raise AssertionError("Browser contracts require the bundled Node.js runtime")
        probe = subprocess.run([cls.node, "--version"], capture_output=True, text=True)
        if probe.returncode != 0:
            raise AssertionError("Browser contracts require a working Node.js runtime")

    def run_module(self, script: str) -> object:
        completed = subprocess.run(
            [self.node, "--input-type=module", "--eval", script],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def test_app_state_tracks_view_brief_and_freshness(self) -> None:
        result = self.run_module(
            f'''import {{ appState, beginView, receiveMeetingBrief }} from {json.dumps(STATE_MODULE)};
beginView("risks");
receiveMeetingBrief({{snapshot_id: "snap-1", freshness: {{state: "partial"}}, warnings: [{{code: "SOURCE_PARTIAL"}}]}});
console.log(JSON.stringify(appState));'''
        )
        self.assertEqual(result["view"], "risks")
        self.assertEqual(result["brief"]["snapshot_id"], "snap-1")
        self.assertEqual(result["freshness"]["state"], "partial")
        self.assertEqual(result["warnings"][0]["code"], "SOURCE_PARTIAL")

    def test_state_rejects_non_object_meeting_brief_payload(self) -> None:
        result = self.run_module(
            f'''import {{ receiveMeetingBrief }} from {json.dumps(STATE_MODULE)};
try {{ receiveMeetingBrief([]); console.log(JSON.stringify({{accepted: true}})); }}
catch (error) {{ console.log(JSON.stringify({{accepted: false, message: error.message}})); }}'''
        )
        self.assertFalse(result["accepted"])
        self.assertIn("meeting brief", result["message"].lower())

    def test_all_javascript_modules_parse_in_the_browser_runtime(self) -> None:
        for path in sorted(STATIC.glob("*.js")):
            completed = subprocess.run(
                [self.node, "--check", str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, f"{path.name}: {completed.stderr}")


if __name__ == "__main__":
    unittest.main()
