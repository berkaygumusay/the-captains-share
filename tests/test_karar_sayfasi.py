import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "foundation"))
import karar_sayfasi  # noqa: E402


class DecisionPageTests(unittest.TestCase):
    def test_every_logged_decision_has_one_current_text(self):
        self.assertEqual([], karar_sayfasi.problems())

    def test_the_page_matches_the_data(self):
        page = karar_sayfasi.PAGE.read_text(encoding="utf-8")
        self.assertEqual(karar_sayfasi.page(), page, "python3 tools/foundation/karar_sayfasi.py çalıştır")
        for decision_id in karar_sayfasi.log_rows():
            self.assertEqual(1, page.count('<article id="%s"' % decision_id), decision_id)


if __name__ == "__main__":
    unittest.main()
