# EpiScope 360 — Hyper Extract Validation Report

All 7 derived Hyper extracts and the preserved original Hyper extract were built/inspected via Tableau Hyper API `0.0.27579`:

| Extract | Rows | Size (bytes) | Schema/Table | Status |
|---------|------|--------------|--------------|--------|
| `WHO-COVID-19-global-data.hyper` (Original Preserved) | 234,867 | 3,211,264 | `"Extract"."Extract"` | PASS (SHA-256 unchanged) |
| `episcope360_who_weekly.hyper` | 86,880 | 4,194,304 | `"Extract"."Extract"` | PASS |
| `episcope360_country_stats.hyper` | 240 | 131,072 | `"Extract"."Extract"` | PASS |
| `episcope360_waves.hyper` | 97 | 65,536 | `"Extract"."Extract"` | PASS |
| `episcope360_forecasts.hyper` | 1,500 | 65,536 | `"Extract"."Extract"` | PASS |
| `episcope360_forecast_metrics.hyper` | 15 | 65,536 | `"Extract"."Extract"` | PASS |
| `episcope360_data_quality.hyper` | 17 | 65,536 | `"Extract"."Extract"` | PASS |
| `episcope360_reporting_coverage.hyper` | 56 | 65,536 | `"Extract"."Extract"` | PASS |

All 7 derived extracts are also packaged directly inside `tableau/EpiScope_360_FINAL.twbx` (`2,170,208` bytes compressed, SHA-256 `0DEB494E6B39C9F2...`).
