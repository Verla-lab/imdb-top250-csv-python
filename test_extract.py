import unittest
from pathlib import Path
from extract import extract


class ChartTests(unittest.TestCase):
    def test_rank_gaps(self):
        rows = extract(Path("fixture.html").read_text())
        self.assertEqual([r["rank"] for r in rows], [1, 3])

    def test_optional_fields(self):
        first, second = extract(Path("fixture.html").read_text())
        self.assertEqual((first["year"], first["rating"]), (2001, 8.7))
        self.assertIsNone(second["year"])
        self.assertIsNone(second["rating"])

    def test_access_page(self):
        self.assertEqual(extract("<title>Access denied</title>"), [])

    def test_canonical_url(self):
        self.assertEqual(extract(Path("fixture.html").read_text())[0]["url"],
                         "https://www.imdb.com/title/tt900000001/")
