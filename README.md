# EpiScope 360 — Global COVID-19 & Epidemiological Intelligence

![EpiScope 360 Banner](assets/thumbnails/EpiScope_360_GitHub_Banner.png)

> **Enterprise public-health analytics & BI portfolio platform** upgrading an existing Tableau COVID-19 project into **12 Midnight Teal Tableau dashboards**, **42 native worksheets**, **7 portable Hyper extracts**, a **DuckDB SQL layer (48 verified queries)**, **algorithmic wave detection (`97` detected waves)**, **chronological forecasting backtesting**, and **automated CI/CD QA**.

---

## Key Verified Metrics (WHO Official Weekly Snapshot: `2020-01-05` to `2026-12-06`)

| Metric | Value | Source / Verification |
|--------|-------|-----------------------|
| **Global Reported Cases** | **779,835,441** | WHO Weekly CSV (`diff = 0` vs cumulative snapshot) |
| **Global Reported Deaths** | **7,120,217** | WHO Weekly CSV (`diff = 0` vs cumulative snapshot) |
| **Reported Case-Fatality Ratio** | **0.913%** | Zero-safe formula (`IF SUM([New_cases]) > 0 ...`) |
| **Reporting Entities** | **240** (234 countries + 6 `XX*` conveyances) | Conveyances excluded from country rankings |
| **India Reported Cases / Deaths** | **45,056,221 / 533,849** | `1.185%` reported CFR · `72.5%` of SEARO |
| **World Bank Population Match** | **214 / 240** (`89.2%`) | `SP.POP.TOTL` (2020–2025, CC BY 4.0) |
| **Data Quality Checks** | **12 PASS · 5 WARN · 0 FAIL** | Live programmatic checks (`src/data_quality.py`) |
| **SQL Analytical Suite** | **48 / 48 PASS** | 9 DuckDB SQL files (`sql/01..09*.sql`) |
| **Automated Test Suite** | **24 / 24 PASS** | `pytest -v` (incl. 3 Tableau DTD regression tests) |
| **Final Packaged Workbook** | `tableau/EpiScope_360_FINAL.twbx` | **2.17 MB** · 12 Dashboards · 42 Worksheets · 7 Hypers |

> **Original Baseline Preserved:** `tableau covid 19.twb` (Tableau 2024.2.2) and `WHO-COVID-19-global-data.hyper` (`234,867` daily rows, `2020-01-03` to `2022-09-19`, `609,247,113` cases / `6,503,894` deaths) are preserved untouched with SHA-256 verification.

---

## Architecture & Pipeline

![Architecture Diagram](assets/diagrams/architecture_diagram.png)

![Data & Quality Pipeline](assets/diagrams/pipeline_diagram.png)

---

## 12 Tableau Dashboards (`Midnight Teal` — `1440 × 900`)

1. **DB_01_Executive_Command** — Global Executive Command Centre (upgraded original `Dashboard 1` + Phone mobile layout)
2. **DB_02_Transmission_Intel** — Weekly, monthly, annual & calendar heatmap transmission intelligence
3. **DB_03_Mortality_Severity** — Mortality trends, zero-safe reported CFR & country scatter
4. **DB_04_WHO_Regional_Intel** — Official WHO regions (`EURO`, `WPRO`, `AMRO`, `SEARO`, `EMRO`, `AFRO`)
5. **DB_05_Country_Benchmarking** — Peer countries & World Bank per-100k population-normalized burden
6. **DB_06_India_Intelligence** — National India WHO reporting vs SEARO & global totals (zero fabricated state data)
7. **DB_07_Pandemic_Waves** — Algorithmic wave detection (`scipy.signal.find_peaks`, 97 waves, sensitivity tested)
8. **DB_08_Geographic_Risk** — Population-normalized global choropleth maps (ISO-2 verified)
9. **DB_09_Statistical_Anomalies** — IQR & robust Z-score CFR outliers + preserved negative adjustments
10. **DB_10_Historical_Forecasting** — Chronological 26w holdout + 3-fold rolling CV across 5 models
11. **DB_11_Trend_Decline** — % change from historical 4w rolling peak (**NOT clinical patient recovery**)
12. **DB_12_Data_Quality_Gov** — Live programmatic DQ matrix & surveillance completeness shift

---

## Quick Start & Reproducibility

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Validate SQL, Hyper metadata, Tableau XML & regression tests
python automation/run_validation.py
python -m pytest -v

# 3. Rebuild DuckDB + 7 Hyper extracts from raw sources (optional)
python -m src.data_pipeline
python -m src.build_tableau_workbook
python -m src.package_twbx
```

**Open in Tableau Desktop:** Double-click `tableau/EpiScope_360_FINAL.twbx` (self-contained, portable, zero hardcoded local paths).

---

## Important Epidemiological Disclosures
- **Historical Surveillance Data**: Reflects WHO-reported counts through `2026-12-06`; NOT real-time monitoring or clinical/diagnostic accuracy.
- **Surveillance Completeness Shift**: Non-null weekly country case reporting dropped from `93.2%` (2021) to `27.9%` (2026).
- **CFR ≠ IFR**: Reported Case-Fatality Ratio divides reported deaths by reported cases and excludes untested/asymptomatic infections.
- **No Patient Recovery Counts**: WHO global data contains no recovery counts; Dashboard 11 measures trend decline from historical peak.
- **Forecasting Scope**: Historical modeling experiment only. India's final 26w window contained all-zero/null reports and is disclosed honestly.

---

## Attribution & License
- **Code & Documentation**: MIT License (`LICENSE`).
- **World Health Organization (WHO) COVID-19 Global Data**: CC BY 4.0 — no endorsement implied.
- **World Bank Total Population (`SP.POP.TOTL`)**: CC BY 4.0.
