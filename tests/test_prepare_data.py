import csv
from pathlib import Path
import unittest

from prepare_data import association_rows, labels, load_catalog

FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_catalog.csv"


class CatalogPreparationTests(unittest.TestCase):
    def test_labels_are_trimmed_and_deduped(self):
        self.assertEqual(labels(" Japan, India, Japan, "), ["India", "Japan"])
        self.assertEqual(labels(" "), ["Not specified"])

    def test_duplicate_source_title_is_rejected(self):
        header = "show_id,type,date_added,release_year,country,listed_in\n"
        row = "key,Movie,,2020,India,Drama\n"
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_catalog(header + row + row)

    def test_missing_country_keeps_one_title_without_known_country(self):
        text = "show_id,type,date_added,release_year,country,listed_in\nkey,TV Show,,2021,,Drama\n"
        self.assertEqual(list(association_rows(load_catalog(text))), [
            ("Not specified", "Drama", "key", "TV Show", 2021, "", "", "key"),
        ])

    def test_synthetic_fixture_round_trips_multi_label_associations(self):
        with FIXTURE.open(newline="", encoding="utf-8") as f:
            fixture = list(csv.DictReader(f))
        titles = {}
        expected = set()
        for row in fixture:
            key = row["show_id"]
            kind, year = row["type"], int(row["release_year"])
            if key not in titles:
                titles[key] = (kind, year, set(), set())
            else:
                self.assertEqual(titles[key][:2], (kind, year))
            titles[key][2].add(row["Country"])
            titles[key][3].add(row["Genre"])
            expected.add((row["Country"], row["Genre"], key, kind, year))
        catalog = [
            (key, kind, year, sorted(countries), sorted(genres), None)
            for key, (kind, year, countries, genres) in titles.items()
        ]
        expanded = list(association_rows(catalog))
        self.assertEqual(len(catalog), 80)
        self.assertEqual(len(expanded), 168)
        self.assertEqual({r[:5] for r in expanded}, expected)
        self.assertEqual(len({r[2] for r in expanded if r[4] == 2021 and r[3] == "TV Show"}), 12)


if __name__ == "__main__":
    unittest.main()
