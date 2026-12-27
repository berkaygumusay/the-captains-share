import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "foundation"))
import okuma  # noqa: E402


class ReadingPageTests(unittest.TestCase):
    def test_the_page_matches_the_data(self):
        self.assertEqual(okuma.page(), okuma.PAGE.read_text(encoding="utf-8"), "python3 tools/foundation/okuma.py çalıştır")

    def test_every_outcome_and_speaker_has_a_turkish_name(self):
        for item in okuma.rows(okuma.CONTACTS, "contacts"):
            self.assertLessEqual(set(item["outcomes"]), set(okuma.OUTCOMES))
        for item in okuma.rows(okuma.SCENES, "crew_scenes"):
            for line in item["lines"]:
                self.assertTrue(line["who"] in okuma.WHO or not line["who"].startswith("crew."), line["who"])


if __name__ == "__main__":
    unittest.main()
