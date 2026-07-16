from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "tools" / "project_audit" / "static"


class StaticApplicationContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.html = (STATIC / "index.html").read_text(encoding="utf-8")
        self.css = (STATIC / "styles.css").read_text(encoding="utf-8")
        self.api = (STATIC / "api.js").read_text(encoding="utf-8")
        self.app = (STATIC / "app.js").read_text(encoding="utf-8")

    def test_semantic_accessible_shell_is_present(self) -> None:
        self.assertEqual(len(re.findall(r"<main\b", self.html)), 1)
        for marker in (
            'class="skip-link"',
            'aria-label="Primary navigation"',
            'aria-live="polite"',
            'id="evidence-drawer"',
            'id="global-search"',
            'name="viewport"',
            'type="module"',
        ):
            self.assertIn(marker, self.html)

    def test_visual_tokens_responsive_focus_and_motion_contract(self) -> None:
        for marker in (
            "--atlantic: #17292d",
            "--quarterdeck: #102125",
            "--parchment: #e9e2cf",
            "--brass: #d7a84e",
            "--sea-glass: #607a78",
            "--signal: #d47b63",
            ":focus-visible",
            "min-height: 44px",
            "@media (max-width: 680px)",
            "prefers-reduced-motion: reduce",
        ):
            self.assertIn(marker, self.css)

    def test_assets_are_local_and_api_has_explicit_errors(self) -> None:
        self.assertNotRegex(self.html + self.css, r"https?://")
        self.assertIn("class ApiError", self.api)
        self.assertIn("AbortController", self.api)
        self.assertIn("renderOverview", self.app)
        self.assertIn("unknown", self.app)


if __name__ == "__main__":
    unittest.main()
