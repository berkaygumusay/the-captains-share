import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("beyin", ROOT / "tools/beyin.py")
beyin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(beyin)


class BrainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=str(self.root), check=True)
        (self.root / "beyin").mkdir()
        for page in beyin.PAGES:
            (self.root / "beyin" / page).write_text("# %s\n" % page, encoding="utf-8")
        (self.root / "beyin/gunluk.md").write_text("# Günlük\n\n%s\n" % beyin.LOG_MARK, encoding="utf-8")
        (self.root / "a.md").write_text("bir", encoding="utf-8")
        self.assertIsNone(beyin.record(self.root, "ilk kayıt", "2026-01-01"))

    def tearDown(self):
        self.temp.cleanup()

    def hook(self, command, **event):
        event["cwd"] = str(self.root)
        done = subprocess.run([sys.executable, str(ROOT / "tools/beyin.py"), command], input=json.dumps(event), capture_output=True, text=True)
        self.assertEqual(0, done.returncode, done.stderr)
        return json.loads(done.stdout) if done.stdout.strip() else None

    def test_recorded_project_ends_quietly(self):
        self.assertEqual(([], [], []), beyin.changes(self.root))
        self.assertIsNone(self.hook("bitis"))

    def test_new_changed_and_deleted_files_are_seen(self):
        (self.root / "b.md").write_text("iki", encoding="utf-8")
        (self.root / "a.md").unlink()
        self.assertEqual((["b.md"], [], ["a.md"]), beyin.changes(self.root))

    def test_stop_asks_once_then_lets_go(self):
        (self.root / "a.md").write_text("değişti", encoding="utf-8")
        answer = self.hook("bitis")
        self.assertEqual("block", answer["decision"])
        self.assertIn("a.md", answer["reason"])
        self.assertIsNone(self.hook("bitis", stop_hook_active=True))

    def test_stop_waits_for_running_background_work(self):
        (self.root / "a.md").write_text("değişti", encoding="utf-8")
        self.assertIsNone(self.hook("bitis", background_tasks=[{"status": "running"}]))

    def test_manual_edits_surface_in_next_session(self):
        (self.root / "a.md").write_text("elle", encoding="utf-8")
        text = self.hook("oturum")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("işlenmemiş", text)
        self.assertIn("a.md", text)

    def test_newest_log_entry_is_first(self):
        beyin.record(self.root, "ikinci  kayıt", "2026-01-02")
        entries = beyin.last_entries((self.root / "beyin/gunluk.md").read_text(encoding="utf-8")).splitlines()
        self.assertTrue(entries[0].startswith("- **2026-01-02** ikinci kayıt"))
        self.assertEqual(2, len(entries))

    def test_empty_summary_is_rejected(self):
        self.assertIsNotNone(beyin.record(self.root, "  "))

    def test_brain_edits_alone_do_not_trigger(self):
        (self.root / "beyin/simdi.md").write_text("yeni durum", encoding="utf-8")
        self.assertEqual(([], [], []), beyin.changes(self.root))

    def test_missing_unknown_and_ranged_decisions(self):
        folder = self.root / "docs/production"
        folder.mkdir(parents=True)
        (folder / "decision-log.csv").write_text("decision_id\nDEC-A-001\nDEC-A-002\nDEC-B-001\n", encoding="utf-8")
        (self.root / "beyin/kararlar.md").write_text("DEC-A-001…002 ve DEC-C-009", encoding="utf-8")
        found = beyin.problems(self.root)
        self.assertIn("kararlar.md içinde yok: DEC-B-001", found)
        self.assertIn("kayıtta olmayan karar: DEC-C-009", found)
        self.assertFalse([item for item in found if "DEC-A" in item])

    def test_broken_link_is_reported(self):
        (self.root / "beyin/simdi.md").write_text("[x](../yok.md) [y](../a.md)", encoding="utf-8")
        self.assertEqual(["kırık bağlantı: simdi.md → ../yok.md"], beyin.problems(self.root))

    def test_session_context_stays_small(self):
        (self.root / "beyin/simdi.md").write_text("x" * 20000, encoding="utf-8")
        self.assertLess(len(beyin.session_context(self.root)), beyin.CONTEXT_LIMIT + 100)


if __name__ == "__main__":
    unittest.main()
