import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / "instagram-follow-audit/scripts/compare.py"


class ExportCheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def archive(self, filename, sections):
        path = self.root / filename
        with ZipFile(path, "w") as archive:
            for name, data in sections.items():
                archive.writestr(f"connections/followers_and_following/{name}.json", json.dumps(data))
        return path

    def run_report(self, *paths):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "@test.name", *map(str, paths), "--as-of", "2026-12-13"],
            text=True, capture_output=True,
        )

    def test_parts_dedup_and_same_day_reruns(self):
        def row(name):
            return {"string_list_data": [{"value": name}]}

        first = self.archive("instagram-test.name-2026-12-12-a.zip", {
            "followers_1": [row("Mutual")],
            "following": {"relationships_following": [row("MUTUAL"), row("Other"), row("other"),
                {"title": "Third", "string_list_data": [{"href": "https://www.instagram.com/_u/Third/"}]}]},
        })
        second = self.archive("instagram-test.name-2026-12-12-b.zip", {"followers_2": [row("third")]})
        report = json.loads(self.run_report(first, second).stdout)
        self.assertEqual([report[k] for k in ("following", "followers", "mutual", "not_following_back")],
                         [3, 2, 2, 1])
        path = Path(report["csv"])
        with path.open(encoding="utf-8-sig", newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), [
                {"username": "other", "profile_url": "https://www.instagram.com/other/"}])
        self.assertEqual(json.loads(self.run_report(first, second).stdout), report)
        empty = self.archive("instagram-test.name-2026-12-13-c.zip",
                             {"following": {"relationships_following": []}, "followers_1": []})
        empty_report = json.loads(self.run_report(empty).stdout)
        self.assertEqual(empty_report["not_following_back"], 0)
        self.assertNotEqual(empty_report["csv"], str(path))
        self.assertTrue(path.exists())

    def test_incomplete_misdated_or_wrong_account_cannot_publish(self):
        with self.subTest("missing middle part"):
            incomplete = self.archive("instagram-test.name-2026-12-13-x.zip",
                                      {"followers_1": [], "followers_3": [], "following": []})
            self.assertNotEqual(self.run_report(incomplete).returncode, 0)
        for filename in ["instagram-test.name-2026-10-07-x.zip", "instagram-test.name2-2026-12-13-x.zip"]:
            with self.subTest(filename):
                archive = self.archive(filename, {"followers_1": [], "following": []})
                self.assertNotEqual(self.run_report(archive).returncode, 0)
        self.assertEqual(list(self.root.glob("*.csv")), [])


if __name__ == "__main__":
    unittest.main()
