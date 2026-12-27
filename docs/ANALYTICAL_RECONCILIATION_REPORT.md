# EpiScope 360 — Analytical Reconciliation Report

## Independent Python / DuckDB Ground Truth Verification
Every headline metric was independently computed from the raw official WHO weekly CSV and verified via DuckDB SQL (`sql/01_global_analysis.sql`–`sql/09_forecast_validation.sql`) and Hyper API inspection.

| Metric | Original Hyper (2020–2022 Daily) | Refreshed WHO Weekly (2020–2026) | Reconciliation Diff | Status |
|--------|----------------------------------|----------------------------------|---------------------|--------|
| Row Count | 234,867 | 86,880 | — | PASS |
| Date Coverage | 2020-01-03 to 2022-09-19 | 2020-01-05 to 2026-12-06 | — | PASS |
| Cadence | Daily (1-day) | Weekly (7-day exact) | — | PASS |
| Entities | 237 | 240 (234 countries + 6 XX* conveyances) | — | PASS |
| Global Cumulative Cases | 609,247,113 | 779,835,441 | `0` | PASS |
| Global Cumulative Deaths | 6,503,894 | 7,120,217 | `0` | PASS |
| Reported CFR (%) | 1.068% | 0.913% | Zero-safe verified | PASS |
| India Cumulative Cases | 44,539,046 | 45,056,221 | `0` | PASS |
| India Cumulative Deaths | 528,355 | 533,849 | `0` | PASS |
| Per-Country Mismatches | 0 / 237 | 0 / 240 | `0` | PASS |

## Key WHO Regional Totals (Latest Snapshot: 2026-12-06)
| WHO Region | Cumulative Cases | Cumulative Deaths |
|------------|------------------|-------------------|
| EURO | 281,698,642 | 2,283,275 |
| WPRO | 208,610,782 | 421,686 |
| AMRO | 193,566,340 | 3,075,184 |
| SEARO | 62,179,374 | 809,387 |
| EMRO | 23,417,911 | 351,975 |
| AFRO | 9,051,407 | 174,424 |
| Unassigned / Territory (18 blank WHO_region) | 1,310,221 | 4,273 |
| OTHER (6 XX* conveyances) | 764 | 13 |

## Zero Cumulative Double-Counting Rule
- Snapshot metrics use `Is_latest_snapshot = TRUE` (DuckDB `Q01`) and `SUM(IF [Is_latest_snapshot] THEN [Cumulative_cases] ELSE 0 END)` in Tableau.
- Period totals use incident `New_cases` / `New_deaths`, which reconcile identically (`diff = 0`) with latest cumulative snapshots across all 240 entities.
