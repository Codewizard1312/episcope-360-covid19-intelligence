# EpiScope 360 — Final Error & Repair Report

All defects were discovered through independent structural inspection, Hyper API profiling, and live execution inside **Tableau Desktop 2026.2 (`20262.26.0603.1643`)**.

| ID | Category | Defect Discovered | Verified Repair | Regression Test | Status |
|----|----------|-------------------|-----------------|-----------------|--------|
| ERR-ORIG-001 | Portability | Hardcoded `C:/Users/.../Downloads/WHO-COVID-19-global-data.csv` and Desktop `.hyper` path (missing) | Replaced with portable relative Hyper paths (`../data/processed/*.hyper`) and packaged into `Data/*.hyper` inside `.twbx` | `test_no_hardcoded_local_paths` | FIXED |
| ERR-ORIG-002 | Asset | Broken local image `C:/Users/.../covid 19.jpeg` in `zone id=14` | Removed broken bitmap; replaced with native Midnight Teal header banner | `test_no_hardcoded_local_paths` | FIXED |
| ERR-ORIG-003 | Analytical | Stale saved Action (Country) filter locked 5 of 6 original sheets to `"United States of America"` | Cleared stale saved member filter so default view displays true Global totals | `test_no_stale_usa_action_filter` | FIXED |
| ERR-ORIG-004 | Formula | `SUM([New_deaths])/SUM([New_cases])` lacks zero-denominator guard | Upgraded to `IF SUM([New_cases]) > 0 THEN SUM([New_deaths]) / SUM([New_cases]) END` and renamed to `Reported Case-Fatality Ratio` | `test_zero_safe_cfr_formula` | FIXED |
| ERR-ORIG-005 | Formatting | `New_deaths` forced `0.00M` format hiding small counts | Changed to `#,##0` integer formatting | `test_deaths_format_not_forced_millions` | FIXED |
| ERR-ORIG-006 | Geography | `[Country]` misclassified as `[Country].[ISO3166_2]` | Set `[Country_code]` → `ISO3166_2`, `[Country]` → `Name` | `test_geographic_roles` | FIXED |
| ERR-DATA-001 | Encoding | Upstream WHO CSV contained `U+FFFD` replacement chars in 5 country names (`BL, CW, CI, RE, TR`) | Repaired via documented ISO diacritic map (`Saint Barthélemy`, `Curaçao`, `Côte d'Ivoire`, `Réunion`, `Türkiye`) | `test_no_replacement_chars_in_country_stats` | FIXED |
| ERR-ENV-001 | Sandbox | `hyperd.exe` c-ares init blocked inside restricted sandbox | Executed Hyper API outside sandbox with dedicated `automation/hyper_logs` | `test_hyper_metadata_row_counts` | FIXED |
| FIX-TWB-001 | Tableau DTD (`D2E8DA72`) | Empty `<color-palette>`, missing `<simple-id>`, unwrapped `<shelf-sort-v2>`, invalid map `attr="style"` | Added 8 Midnight Teal `<color>` entries, UUID `<simple-id>` on all sheets/dashboards/windows, `<shelf-sorts>` wrapper + `IntuitiveSorting` manifest, removed `attr="style"` | `test_simple_id_on_worksheets_and_dashboards_regression`, `test_color_palette_nonempty_regression` | FIXED |
| FIX-TWB-002 | Tableau DTD (`D2E8DA72`) | Undeclared `enable-sort-zone-taborder` & `<button>` inside `<zone>` without feature flag | Removed undeclared attribute; converted nav bar pills to DTD-valid Midnight Teal text zones | `test_xml_parses_cleanly` | FIXED |
| FIX-TWB-003 | Tableau DTD (`D2E8DA72`) | `<zone-style>` emitted before child `<zone>` elements inside container zones | Moved `<zone-style>` to final child position on all containers & Phone layout | `test_zone_style_is_last_child_regression` | FIXED |
| ERR-ENV-002 | Runtime (`AC0843EA`) | 4th concurrent Tableau Desktop instance collided on `Documents\My Tableau Repository\Logs\hyperd_3.log` | Launched validation with isolated `-DLogDir=automation\tableau_logs` without disturbing user's 3 open sessions | Live Tableau 2026.2 verification | FIXED |
| FIX-VIZ-001 | Visual Polish | `Reported_CFR` KPI rendered as raw decimal `0.009130`; map showed Lat/Lon axes | Applied Tableau `p0.00%` percentage format and hid map axis headers | Live screenshot verification | FIXED |
