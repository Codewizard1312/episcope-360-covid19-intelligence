# EpiScope 360 — Data Dictionary (`episcope360_who_weekly.hyper`)

| Column | Type | Description |
|--------|------|-------------|
| `Date_reported` | DATE | Weekly WHO reporting Sunday (`2020-01-05` to `2026-12-06`) |
| `Country_code` | TEXT | ISO-3166 alpha-2 code (`IN`, `US`, `BR`, etc.; `XX*` for conveyances) |
| `Country` | TEXT | Official country/territory name (UTF-8 repaired for 5 entities) |
| `WHO_region` | TEXT | Raw WHO region code (`EURO`, `AMRO`, `AFRO`, `WPRO`, `EMRO`, `SEARO`, `OTHER`, or blank) |
| `WHO_region_clean` | TEXT | Clean region code (blanks mapped to `Unassigned / Territory`) |
| `WHO_region_name` | TEXT | Human-readable WHO region label |
| `New_cases` | DOUBLE | Weekly incident reported cases (`NULL` preserved, negatives preserved) |
| `Cumulative_cases` | BIGINT | Cumulative reported cases as of `Date_reported` (never sum across dates!) |
| `New_deaths` | DOUBLE | Weekly incident reported deaths (`NULL` preserved, negatives preserved) |
| `Cumulative_deaths` | BIGINT | Cumulative reported deaths as of `Date_reported` |
| `Year` / `Month` | BIGINT | Derived calendar year & month |
| `is_conveyance` | BOOL | `TRUE` for 6 `XX*` international conveyances excluded from country rankings |
| `is_missing_new_cases` / `is_missing_new_deaths` | BOOL | Flags blank (unreported) weeks |
| `is_negative_cases_adj` / `is_negative_deaths_adj` | BOOL | Flags official negative retrospective corrections |
| `Reporting_status` | TEXT | `Positive Reported`, `Zero Reported`, `Negative Adjustment`, `Missing / Unreported` |
| `Population` | DOUBLE | World Bank `SP.POP.TOTL` (214/240 matched ISO-2; `NULL` for unmatched) |
| `Population_year` | DOUBLE | Year of World Bank population denominator (2025 used for 2026) |
| `ISO3_code` | TEXT | ISO-3166 alpha-3 code from World Bank |
| `Cases_per_100k` / `Deaths_per_100k` | DOUBLE | Weekly population-normalized rates per 100,000 |
| `Cumulative_cases_per_100k` / `Cumulative_deaths_per_100k` | DOUBLE | Cumulative population-normalized rates per 100,000 |
| `Rolling_4w_cases` / `Rolling_4w_deaths` | DOUBLE | Country-level 4-week rolling averages |
| `Prev_year_new_cases` | DOUBLE | 52-week lagged incident cases for YoY comparisons |
| `Is_latest_snapshot` | BOOL | `TRUE` only on `2026-12-06` (safe cumulative snapshot aggregation) |
