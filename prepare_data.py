#!/usr/bin/env python3
"""Create a Tableau association table from the pinned Kaggle export."""
import argparse
import csv
from datetime import datetime
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

SOURCE_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/shivamb/netflix-shows"
    "?datasetVersionNumber=5"
)
SOURCE_HASH = "df1f4ad2027a5a14c3a33932ef0d4054565ff88adf92b7f263601b70fdc6f3f3"
FIELDS = [
    "Country", "Genre", "show_id", "type", "release_year",
    "Known Country", "movie_id", "tv_id",
]
KINDS = {"Movie", "TV Show"}
UNKNOWN = "Not specified"


def get_source(local):
    if local is None:
        with urlopen(SOURCE_URL, timeout=60) as response:
            payload = response.read()
    else:
        payload = local.read_bytes()
    if payload.startswith(b"PK"):
        with ZipFile(io.BytesIO(payload)) as archive:
            payload = archive.read("netflix_titles.csv")
    actual = sha256(payload).hexdigest()
    if actual != SOURCE_HASH:
        raise ValueError(f"Source hash mismatch. Expected {SOURCE_HASH}, got {actual}.")
    return payload.decode("utf-8-sig")


def labels(value):
    return sorted({part.strip() for part in value.split(",") if part.strip()}) or [UNKNOWN]


def load_catalog(text):
    required = {"show_id", "type", "date_added", "release_year", "country", "listed_in"}
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Source is missing at least one required column.")
    seen = set()
    catalog = []
    for row in reader:
        show_id, kind = row["show_id"].strip(), row["type"].strip()
        if not show_id or show_id in seen or kind not in KINDS:
            raise ValueError(f"Duplicate or invalid title key/type at CSV line {reader.line_num}.")
        seen.add(show_id)
        year = int(row["release_year"])
        added = row["date_added"].strip()
        catalog.append((show_id, kind, year, labels(row["country"]), labels(row["listed_in"]),
                        datetime.strptime(added, "%B %d, %Y").date() if added else None))
    return catalog


def association_rows(catalog):
    for show_id, kind, year, countries, genres, _ in catalog:
        for country, genre in product(countries, genres):
            yield (country, genre, show_id, kind, year, country if country != UNKNOWN else "",
                   show_id if kind == "Movie" else "", show_id if kind == "TV Show" else "")


def summarize(catalog, rows):
    countries, genres = {}, {}
    cohorts, formats = {}, {}
    for show_id, kind, year, co, ge, _ in catalog:
        formats[kind] = formats.get(kind, 0) + 1
        cohorts.setdefault(str(year), {}).setdefault(kind, 0)
        cohorts[str(year)][kind] += 1
        for country in set(co) - {UNKNOWN}:
            countries[country] = countries.get(country, 0) + 1
        for genre in set(ge) - {UNKNOWN}:
            genres[genre] = genres.get(genre, 0) + 1
    dates = sorted(date.isoformat() for *_, date in catalog if date)
    return {
        "source_csv_sha256": SOURCE_HASH,
        "titles": len(catalog),
        "association_rows": len(rows),
        "formats": formats,
        "countries": len(countries),
        "genres": len(genres),
        "release_year_min": min(map(int, cohorts)),
        "release_year_max": max(map(int, cohorts)),
        "date_added_min": dates[0],
        "date_added_max": dates[-1],
        "undated_titles": len(catalog) - len(dates),
        "titles_without_country": sum(co == [UNKNOWN] for _, _, _, co, _, _ in catalog),
        "multiple_country_titles": sum(len(co) > 1 for _, _, _, co, _, _ in catalog),
        "multiple_genre_titles": sum(len(ge) > 1 for _, _, _, _, ge, _ in catalog),
        "top_countries": sorted(countries.items(), key=lambda kv: (-kv[1], kv[0]))[:8],
        "top_genres": sorted(genres.items(), key=lambda kv: (-kv[1], kv[0]))[:8],
        "release_cohorts": dict(sorted(cohorts.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Local v5 ZIP or extracted source CSV")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "data")
    args = parser.parse_args()
    catalog = load_catalog(get_source(args.source))
    associations = list(association_rows(catalog))
    summary = summarize(catalog, associations)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "catalog_associations.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(associations)
    (args.output_dir / "validation.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"{summary['titles']:,} unique titles, {summary['association_rows']:,} associations.")


if __name__ == "__main__":
    main()
