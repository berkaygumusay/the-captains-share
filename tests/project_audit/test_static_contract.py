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
        self.dom = (STATIC / "dom.js").read_text(encoding="utf-8") if (STATIC / "dom.js").exists() else ""
        self.state = (STATIC / "state.js").read_text(encoding="utf-8") if (STATIC / "state.js").exists() else ""
        self.meeting_brief = (
            (STATIC / "meeting-brief.js").read_text(encoding="utf-8")
            if (STATIC / "meeting-brief.js").exists()
            else ""
        )
        self.project_map = (
            (STATIC / "project-map.js").read_text(encoding="utf-8")
            if (STATIC / "project-map.js").exists()
            else ""
        )
        self.editor = (
            (STATIC / "editor.js").read_text(encoding="utf-8")
            if (STATIC / "editor.js").exists()
            else ""
        )
        self.jobs = (STATIC / "jobs.js").read_text(encoding="utf-8") if (STATIC / "jobs.js").exists() else ""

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
            "jobsController(api)",
            "renderJobs",
            "restoreDialogFocus",
        ):
            self.assertIn(marker, self.app)

    def test_client_avoids_dynamic_code_html_injection_and_storage(self) -> None:
        combined = self.api + self.app + self.file_references + self.dom + self.state + self.meeting_brief + self.project_map + self.editor + self.jobs
        for forbidden in ("eval(", "new Function", ".innerHTML", "localStorage", "sessionStorage"):
            self.assertNotIn(forbidden, combined)

    def test_jobs_use_declarative_persistent_accessible_contract(self) -> None:
        for marker in (
            'client.get("/api/jobs")',
            "/api/job-runs/",
            "/cancel",
            'setAttribute("role", "log")',
            'setAttribute("aria-live", "off")',
            'setAttribute("aria-live", "polite")',
            "lastKnownGood",
            "timeout_seconds",
            "output_limit",
            "finished_snapshot_id",
            "currentViewCleanup",
        ):
            self.assertIn(marker, self.jobs + self.app)
        self.assertNotIn("/api/actions", self.api + self.app + self.jobs)
        for marker in (".job-grid", ".job-log", ".job-cancel", "job-card-enter"):
            self.assertIn(marker, self.css)

    def test_editor_has_explicit_prepare_apply_conflict_and_restore_states(self) -> None:
        for marker in (
            "dirty",
            "openQuickEditor",
            "openFullEditor",
            "prepareCommand",
            "renderDiffConfirmation",
            "applyPreparedCommand",
            "RESOURCE_REVISION_CONFLICT",
            "renderConflict",
            "restoreCommand",
        ):
            self.assertIn(marker, self.editor)

    def test_editor_uses_fresh_authority_native_dialogs_and_dirty_guards(self) -> None:
        for marker in (
            'id="quick-editor"',
            'id="diff-confirmation"',
            'aria-describedby="editor-status"',
            'aria-describedby="editor-status unsupported-editor-explanation"',
        ):
            self.assertIn(marker, self.html)
        for marker in (
            'api.get("/api/snapshot")',
            "snapshot.revisions.find",
            'revision.kind === kind',
            'window.addEventListener("beforeunload"',
            "restoreEditorFocus",
        ):
            self.assertIn(marker, self.editor)

    def test_editor_exposes_only_implemented_mutations_and_truthful_unsupported_copy(self) -> None:
        combined = self.app + self.meeting_brief + self.project_map + self.editor + self.html
        for marker in ("work.transition", "decision.append", "Düzenleme bu sürümde kapalı"):
            self.assertIn(marker, combined)
        for forbidden in (
            "risk.update",
            "risk.archive",
            "action.update",
            "artifact.archive",
            "Kalıcı olarak sil",
        ):
            self.assertNotIn(forbidden, combined)

    def test_command_client_reuses_in_memory_session_retry_for_editor_posts(self) -> None:
        self.assertIn("async command(path, body, options", self.api)
        self.assertIn("return this.post(path, body, options)", self.api)
        self.assertNotIn("localStorage", self.api + self.editor)
        self.assertNotIn("sessionStorage", self.api + self.editor)

    def test_editor_visual_contract_has_change_rail_paper_diff_and_mobile_fit(self) -> None:
        for marker in (
            ".change-step-rail",
            ".diff-paper",
            ".quick-editor",
            ".full-editor",
            "var(--motion-fast)",
            "var(--motion-view)",
            "var(--motion-drawer)",
        ):
            self.assertIn(marker, self.css)
        mobile = self.css[self.css.rfind("@media (max-width: 680px)") : self.css.rfind("@media (prefers-reduced-motion: reduce)")]
        self.assertIn(".editor-layout", mobile)
        self.assertIn("minmax(0, 1fr)", mobile)

    def test_editor_bounds_full_successor_payload_and_guards_spa_navigation(self) -> None:
        for marker in (
            "DECISION_FIELDS",
            "TextEncoder",
            "> 3800",
            "reportValidity",
            "guardEditorNavigation",
            "onEditorClosed",
            "crypto.randomUUID",
        ):
            self.assertIn(marker, self.editor + self.app)

    def test_post_client_keeps_short_lived_session_capability_in_memory(self) -> None:
        for marker in (
            'request("/api/session")',
            "sessionCapability",
            '"X-Project-Session"',
            "getSessionCapability",
        ):
            self.assertIn(marker, self.api)
        self.assertNotIn("localStorage", self.api)
        self.assertNotIn("sessionStorage", self.api)

    def test_meeting_brief_modules_and_api_contract_are_present(self) -> None:
        self.assertIn('from "./meeting-brief.js"', self.app)
        self.assertIn('from "./dom.js"', self.app)
        self.assertIn('from "./state.js"', self.app)
        self.assertIn('api.get("/api/meeting-brief")', self.app)
        self.assertIn("export const appState", self.state)
        self.assertIn("export function renderMeetingBrief", self.meeting_brief)
        for marker in (
            "renderHealthStrip",
            "renderFocus",
            "renderAttention",
            "renderWorkflow",
            "renderPassage",
            "renderRecentActivity",
        ):
            self.assertIn(marker, self.meeting_brief)

    def test_all_destinations_are_reachable_without_positional_hiding(self) -> None:
        self.assertNotIn(".nav-item:nth-of-type(n+6)", self.css)
        self.assertIn('id="more-navigation"', self.html)
        self.assertIn('aria-label="Daha fazla bölüm"', self.html)
        for view in (
            "overview",
            "work",
            "risks",
            "actions",
            "dependencies",
            "decisions",
            "scope",
            "research",
            "files",
            "project-map",
            "fixtures",
            "jobs",
            "audit",
            "git-history",
            "working-changes",
        ):
            self.assertIn(f'data-view="{view}"', self.html)

    def test_navigation_focus_freshness_and_motion_contract(self) -> None:
        for marker in (
            'aria-current="page"',
            "focusViewHeading",
            "announceViewChange",
            "setActiveNavigation",
            "showFreshness",
        ):
            self.assertIn(marker, self.app + self.state)
        for marker in (
            "--mist-navy: #142a33",
            "--deep-sound: #0b1b22",
            "--navigation-paper: #e8e3d6",
            "--oxidized-copper: #b86b45",
            "--signal-teal: #4fa6a1",
            "--warning-brass: #d0a14a",
            "--motion-fast: 160ms",
            "--motion-view: 210ms",
            "--motion-drawer: 240ms",
            "--ease-out: cubic-bezier(.22, 1, .36, 1)",
            ".page-enter",
            "animation: none",
            "transition-duration: 0.01ms",
        ):
            self.assertIn(marker, self.css)

    def test_refresh_failure_preserves_the_last_successful_brief(self) -> None:
        for marker in (
            "showRefreshFailure",
            "Son başarılı görünüm korunuyor",
            'addEventListener("click", refreshOverview)',
        ):
            self.assertIn(marker, self.app)

    def test_reduced_motion_override_follows_every_animation_rule(self) -> None:
        reduced_motion = self.css.rfind("@media (prefers-reduced-motion: reduce)")
        self.assertGreater(reduced_motion, self.css.rfind("@keyframes page-enter"))
        self.assertGreater(reduced_motion, self.css.rfind("@keyframes drawer-enter"))
        self.assertGreater(reduced_motion, self.css.rfind("@keyframes rail-rise"))
        self.assertGreater(reduced_motion, self.css.rfind("@keyframes more-enter"))

    def test_reduced_motion_disables_every_animation_including_loading(self) -> None:
        reduced = self.css[self.css.rfind("@media (prefers-reduced-motion: reduce)") :]
        self.assertIn("animation: none !important", reduced)
        self.assertIn("*, *::before, *::after", reduced)
        self.assertIn(".loading-compass", self.css)
        self.assertIn("animation: bearing", self.css)

    def test_mobile_search_control_keeps_a_visible_touch_target(self) -> None:
        self.assertIn('class="search-icon"', self.html)
        self.assertIn('class="search-label"', self.html)
        self.assertIn("#search-button { min-width: 44px", self.css)
        self.assertIn("#search-button .search-icon { display:", self.css)
        mobile = self.css[self.css.rfind("@media (max-width: 680px)") : self.css.rfind("@media (prefers-reduced-motion: reduce)")]
        self.assertIn(".topbar { flex-wrap: wrap", mobile)
        self.assertIn("#search-button .search-label { display: inline", mobile)

    def test_secondary_mobile_location_and_document_title_are_updated(self) -> None:
        for marker in (
            "MOBILE_PRIMARY_VIEWS",
            'moreButton.setAttribute("aria-current", "page")',
            'moreButton.removeAttribute("aria-current")',
            'moreButton.classList.toggle("is-context-active", secondary)',
            ".mobile-nav-item.is-context-active",
            "document.title = `${title} · The Captain's Share`",
        ):
            self.assertIn(marker, self.app + self.state + self.css)
        self.assertNotIn("aria-pressed", self.html + self.state)

    def test_view_change_announcement_is_screen_reader_only_and_toasts_clear_mobile_nav(self) -> None:
        for marker in (
            'id="view-announcer"',
            'class="sr-only"',
            'document.querySelector("#view-announcer")',
            ".sr-only {",
        ):
            self.assertIn(marker, self.html + self.app + self.css)
        mobile = self.css[self.css.rfind("@media (max-width: 680px)") : self.css.rfind("@media (prefers-reduced-motion: reduce)")]
        self.assertIn(".toast-region { bottom: calc(82px + env(safe-area-inset-bottom))", mobile)

    def test_navigation_paper_metadata_uses_aa_contrast_tokens(self) -> None:
        def color(token: str) -> str:
            match = re.search(rf"{re.escape(token)}:\s*(#[0-9a-f]{{6}})", self.css)
            self.assertIsNotNone(match, token)
            return match.group(1)

        def luminance(value: str) -> float:
            channels = [int(value[index : index + 2], 16) / 255 for index in (1, 3, 5)]
            linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        paper = luminance(color("--navigation-paper"))
        for token in ("--paper-meta", "--paper-copper", "--paper-route"):
            foreground = luminance(color(token))
            ratio = (max(paper, foreground) + 0.05) / (min(paper, foreground) + 0.05)
            self.assertGreaterEqual(ratio, 4.5, token)
        for selector in (
            ".focus-facts dt { color: var(--paper-meta)",
            ".attention-meta { margin: 7px 0 0; color: var(--paper-meta)",
            ".passage-state { display: block; color: var(--paper-meta)",
            ".recent-meta { color: var(--paper-meta)",
            ".brief-empty { color: var(--paper-meta)",
        ):
            self.assertIn(selector, self.css)

    def test_mobile_passage_rail_is_vertical_and_never_clipped(self) -> None:
        mobile = self.css[self.css.rfind("@media (max-width: 680px)") : self.css.rfind("@media (prefers-reduced-motion: reduce)")]
        self.assertIn(".passage-rail { grid-template-columns: 1fr; min-width: 0", mobile)
        self.assertIn(".passage-stop { display: grid", mobile)
        self.assertNotIn("min-width: 800px", mobile)
        self.assertNotIn(".brief-passage { overflow-x: auto", mobile)

    def test_project_map_module_has_selection_relationship_and_context_contract(self) -> None:
        self.assertIn('from "./project-map.js"', self.app)
        for marker in (
            "renderProjectMap",
            "selectNode",
            "connectedEdges",
            "renderNodeInspector",
            "copyCodexContext",
            "aria-pressed",
            "incoming",
            "outgoing",
        ):
            self.assertIn(marker, self.project_map)
        self.assertNotIn("<svg", self.project_map.lower())
        self.assertNotIn("innerHTML", self.project_map)

    def test_project_map_uses_deterministic_kind_lanes_and_mobile_safe_layout(self) -> None:
        combined = self.project_map + self.css
        for marker in (
            "map-lanes",
            "map-lane",
            "map-node",
            "map-node-inspector",
            "map-mode-button",
            "connectedNodeIds",
            "grid-template-columns",
            "minmax(0, 1fr)",
            "--motion-fast: 160ms",
            "--motion-view: 210ms",
        ):
            self.assertIn(marker, combined)
        mobile = self.css[self.css.rfind("@media (max-width: 680px)") : self.css.rfind("@media (prefers-reduced-motion: reduce)")]
        self.assertIn(".project-map-layout { grid-template-columns: minmax(0, 1fr)", mobile)
        self.assertIn(".map-lanes { grid-template-columns: minmax(0, 1fr)", mobile)
        self.assertNotIn("min-width: 800px", mobile)

    def test_global_search_uses_normalized_api_request_ordering_and_match_kinds(self) -> None:
        self.assertIn("/api/search?query=", self.app)
        self.assertIn("searchRequestId", self.app)
        self.assertIn("requestId !== searchRequestId", self.app)
        self.assertIn("renderSearchResults", self.app)
        self.assertIn("match_kind", self.app)
        search_source = self.app[
            self.app.index("async function performSearch") : self.app.index("function restoreDialogFocus")
        ]
        self.assertNotIn("/api/files?query=", search_source)

    def test_record_views_define_deliberate_columns_and_authoritative_sources(self) -> None:
        for kind in ("work", "decisions", "dependencies", "scope", "research"):
            self.assertIn(f"{kind}: {{", self.app)
        for marker in (
            "EXPERT_VIEW_CONFIG",
            "columns:",
            "source:",
            "Yetkili kaynak",
            "dependency-register.csv",
            "decision-log.csv",
            "scope-register.csv",
            "research-register.csv",
        ):
            self.assertIn(marker, self.app)
        for message in (
            "Kayıtlı açık risk yok.",
            "Kayıtlı aksiyon yok.",
            "Bağımlılık veya blokaj kaydı yok.",
        ):
            self.assertIn(message, self.app)
        self.assertIn("emptyMessage", self.app)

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
            "prepare/apply",
            "JOB_HISTORY_RECOVERY_REQUIRED",
            "source hashes",
        ):
            self.assertIn(marker, guide)
        self.assertIn("Project command center", readme)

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
