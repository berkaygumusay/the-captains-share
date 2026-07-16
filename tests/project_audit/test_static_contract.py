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
        self.file_references = (STATIC / "file-references.js").read_text(
            encoding="utf-8"
        )

    def test_semantic_accessible_shell_is_present(self) -> None:
        self.assertEqual(len(re.findall(r"<main\b", self.html)), 1)
        for marker in (
            'class="skip-link"',
            'aria-label="Ana gezinme"',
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

    def test_detail_views_navigation_search_and_actions_are_present(self) -> None:
        for marker in (
            "renderPassage",
            "renderRisks",
            "renderFiles",
            "renderRecords",
            "renderFixtures",
            "renderTests",
            "renderGitHistory",
            "renderWorkingChanges",
            "history.pushState",
            'addEventListener("popstate"',
            "event.metaKey || event.ctrlKey",
            "navigator.clipboard.writeText",
            "api.pollAction",
            "REQUEST_TIMED_OUT",
            "output_truncated",
            "restoreDialogFocus",
        ):
            self.assertIn(marker, self.app)

    def test_client_avoids_dynamic_code_html_injection_and_storage(self) -> None:
        combined = self.api + self.app + self.file_references
        for forbidden in ("eval(", "new Function", ".innerHTML", "localStorage", "sessionStorage"):
            self.assertNotIn(forbidden, combined)

    def test_file_reference_module_contract_is_present(self) -> None:
        for marker in (
            "createFileReferenceIndex",
            "tokenizeFileReferences",
            "new RegExp",
            "matchAll",
        ):
            self.assertIn(marker, self.file_references)

        combined = self.app + self.css
        for marker in (
            'from "./file-references.js"',
            "appendLinkedText",
            "linkedTextElement",
            "openFileChoices",
            "source-line-target",
            "openFileDetail(record.path",
        ):
            self.assertIn(marker, combined)
        self.assertNotIn('navigate("files")', self.app)

    def test_operator_documentation_has_exact_local_contract(self) -> None:
        guide = (ROOT / "docs" / "project-audit-desk.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for marker in (
            "python3 tools/run_project_audit.py",
            "http://127.0.0.1:8765",
            "Ctrl-C",
            "tests",
            "week2-verifier",
            "read-only",
        ):
            self.assertIn(marker, guide)
        self.assertIn("Project audit desk", readme)

    def test_user_interface_copy_is_turkish_and_terms_are_preserved(self) -> None:
        for marker in (
            "Proje kontrol masası",
            "Kaptanın haritası",
            "Açık riskler",
            "Projede ara",
            "Haritayı yenile",
        ):
            self.assertIn(marker, self.html)

        for marker in (
            'toLocaleTimeString("tr-TR")',
            "Yetkili kaynak",
            "Kaynak yolunu kopyala",
            "Kayıt bulunamadı",
            "Tekrar dene",
            "Çalışma ağacı temiz",
        ):
            self.assertIn(marker, self.app)

        for preserved in ("fixture", "Git"):
            self.assertIn(preserved, self.html + self.app)

        for dynamic_source in (
            "item.label",
            "item.summary",
            "warning.message",
            "fixture.purpose",
            "record[column.key]",
        ):
            self.assertIn(dynamic_source, self.app)


if __name__ == "__main__":
    unittest.main()
