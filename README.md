# Streaming Catalog Analytics

**Interactive Business Intelligence Dashboard | Tableau**

![Native Tableau dashboard showing the four KPIs with all filters set to All, country and genre rankings, content composition, and the release-year trend](assets/dashboard-preview.png)

*Tableau Desktop export of the approved V2.1 dashboard with all filters set to All.*

Explore the composition of a historical streaming catalog. The executive overview uses distinct-title KPIs, ranked country and genre views, a content-format comparison, and a release-year trend. Use the country, genre, and content type filters to focus all eight views. The insights panel summarizes the full snapshot.

## Open in Tableau

Open `streaming-catalog-v2.1.twb` locally in Tableau Desktop. Keep `data/catalog_associations.csv` in its relative location. If Tableau prompts for the connection, select that file. The dashboard uses a fixed 1,320 × 964 canvas. The ranked lists can be scrolled to see additional categories.

The final V2.1 workbook opened and rendered all eight worksheets in **Tableau Desktop 2026.3 for Apple silicon** using the relative CSV connection. The native Tableau PNG passed final visual review. With Country, Genre, and Content type set to **(All)**, the dashboard returned **8,807 titles, 6,131 movies, 2,676 TV shows, and 122 country labels**. A separate Tableau validation copy returned **7 distinct titles** for **Japan + Documentaries + Movie**. The release workbook saves all three filters at **(All)**.

## Historical snapshot and metrics

- **Coverage** — Kaggle v5, corresponding to an export updated September 27, 2021. Recorded catalog-addition dates run January 1, 2008–September 25, 2021. Ten records have no recorded addition date. Release years run 1925–2021. The trend focuses on release-year cohorts from 2010 to 2021.
- **Total titles, Movies, TV shows** — Distinct `show_id` values within the current filter selection, with Movies and TV shows calculated from their respective sets of IDs. Baseline counts are **8,807 total**, **6,131 movies** and **2,676 TV shows**.
- **Countries represented** — Distinct nonblank country labels on the filtered titles. There are **122 labels** in the full snapshot, with country attribution missing on 831 titles. Country means a dataset tag associated with a title. It measures neither streaming availability in a market nor who produced the title.
- **Rankings and trend** — Count distinct title IDs within each plotted group. One title may count once in each of several associated countries or genres. Adding category counts can therefore exceed the unique catalog total. A year represents when a title was first released as recorded in the source.
- **Historical findings** — Movies represent **69.6%** of titles. The United States is the leading country label with **3,690** distinct titles. In the 2021 release cohort, **315 TV shows** and **277 movies** appear in the snapshot. The snapshot ends in September 2021 and does not support a full-year or current-catalog comparison.

## Source, rights and reproducibility

This version independently downloads **Shivam Bansal’s Netflix Movies and TV Shows, Kaggle dataset version 5**. Kaggle lists the upload as **CC0**. This edition uses only title IDs, format, release year, country and genre labels, plus derived metrics. The release files exclude source titles, names of cast and directors, descriptions, artwork, raw downloads and the archived CMU CSV. CC0 applies to rights held by the party making the dedication. The listing does not establish clearance of separate third-party rights or imply endorsement. [Kaggle dataset and declared license](https://www.kaggle.com/shivamb/netflix-shows/data) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

Run the standard-library preparation script with Python 3:

```bash
python3 prepare_data.py
python3 -m unittest discover -s tests
```

Use `python3 prepare_data.py --source /path/to/v5.zip` if you have the original v5 ZIP or CSV locally. The extraction verifies the CSV’s SHA-256 against the pinned version. The script checks title keys, trims and deduplicates comma-separated labels, retains missing associations and writes a deterministic table with a row per title–country–genre association. It also writes `data/validation.json` with unfiltered validation totals, period bounds and ranked counts. The original synthetic demo CSV is retained under `tests/fixtures/` for regression tests and is independent of the live dashboard data.

## Academic work and AI-assisted portfolio refinement

**Original CMU work.** I designed and presented an individual Tableau dashboard at Carnegie Mellon University to explore catalog content by country, format, genre, and release year. The archived workbook and walkthrough document that work.

**AI-assisted V2.** This edition adapted a separate copy of the known-working corrected workbook. The executive layout, filter controls, data pipeline, validation tests, and findings from the pinned public snapshot were assembled for this edition.

**AI-assisted V2.1.** This visual refinement widens the genre headers, standardizes chart spacing, and centers the four KPI cards. The trend marks show tooltips with exact values, and a display calculation labels each filtered series at its first visible point, a representative peak, and its last visible point. The analytical metrics, date range, data preparation, and filters are unchanged by this visual pass.
