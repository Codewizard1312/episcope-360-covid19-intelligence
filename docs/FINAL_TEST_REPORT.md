# EpiScope 360 — Final Automated Test & Performance Report

## Test Summary
| Suite | Total | Passed | Failed |
|-------|-------|--------|--------|
| Structural XML Validator (`automation/run_validation.py`) | 15 | 15 | 0 |
| DuckDB SQL Analytical Suite (`sql/01..09*.sql`) | 48 | 48 | 0 |
| Pytest Automated Suite (`pytest -v`) | 24 | 24 | 0 |
| Programmatic Data Quality Checks (`src/data_quality.py`) | 17 | 12 PASS / 5 WARN | 0 FAIL |
| **Tableau Desktop 2026.2 Runtime Screenshots** | 12 | 12 | 0 |

## Measured Performance (11th Gen i5-1135G7, 7.65 GB RAM)
- Full Python ETL + Wave Detection + 5-Model Forecasting + DuckDB + 7 Hypers: **~25 s**
- `pytest -v` (24 tests): **1.89 s**
- `EpiScope_360_FINAL.twb` size: **378 KB**
- `EpiScope_360_FINAL.twbx` packaged size: **2.17 MB** (compressed w/ 7 Hyper extracts)
- Local `episcope360.duckdb` size: **6.04 MB** (gitignored, reproducible)
- Portable `.twbx` open time in Tableau Desktop 2026.2: **~18–25 s**
- Peak Tableau Desktop memory (7 extracts, 12 dashboards): **~765–1,026 MB** working set
