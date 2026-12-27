# EpiScope 360 — Data Assets & Provenance

## Original Preserved Baseline (Untouched)
- `WHO-COVID-19-global-data.hyper` — 234,867 daily rows (2020-01-03 to 2022-09-19), 237 entities, 3,211,264 bytes.
- SHA-256: `EA9F4B15AA1D38613BF6B20C446079842B19646BD2D39D7F0ACFBC1E1E274247`

## Refreshed Official Datasets (CC BY 4.0)
1. **WHO COVID-19 Global Data (Weekly)**
   - URL: `https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-data.csv`
   - Last-Modified: `Tue, 22 Dec 2026 05:57:42 GMT`
   - Coverage: `2020-01-05` to `2026-12-06` (362 consecutive 7-day weeks, 86,880 rows, 240 entities)
   - Totals: **779,835,441** reported cases | **7,120,217** reported deaths | **0.913%** reported CFR
   - Reconciliation: Exact zero difference (`SUM(New) == SUM(latest Cumulative)` across every entity)
   - License: CC BY 4.0 — attribution required, no WHO endorsement implied.

2. **World Bank Total Population (`SP.POP.TOTL`)**
   - URL: `https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=2020:2025&format=json&per_page=2000`
   - Last Updated: `2026-12-16`
   - Coverage: 214 of 240 WHO entities matched on ISO-2 (26 minor territories / Holy See / 6 XX* conveyances kept `NULL`).
   - License: CC BY 4.0.

## Derived Tableau Hyper Extracts (`data/processed/`)
| File | Rows | Purpose |
|------|------|---------|
| `episcope360_who_weekly.hyper` | 86,880 | Enriched WHO weekly fact table with flags & per-100k rates |
| `episcope360_country_stats.hyper` | 240 | Country snapshot, global/regional shares, CFR IQR flags, peak decline |
| `episcope360_waves.hyper` | 97 | Algorithmic waves (Global, WHO Regions, Top 15 countries incl. India) |
| `episcope360_forecasts.hyper` | 1,500 | Chronological train/test actuals, backtest predictions, 8w horizon |
| `episcope360_forecast_metrics.hyper` | 15 | MAE, RMSE, WAPE, MASE, 95% PI coverage, 3-fold rolling CV |
| `episcope360_data_quality.hyper` | 17 | Live programmatic DQ checks (12 PASS, 5 WARN, 0 FAIL) |
| `episcope360_reporting_coverage.hyper` | 56 | Year × WHO Region reporting completeness matrix |
