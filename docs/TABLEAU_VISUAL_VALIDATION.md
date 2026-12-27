# EpiScope 360 — Tableau Runtime & Visual Validation Report

- **Tableau Version Tested**: Tableau Desktop `2026.2` (`20262.26.0603.1643`)
- **Pre-existing User Sessions**: PIDs `18920`, `26152`, `26768` (`AEGIS_360_FINAL_POLISHED`) — **never touched or terminated**.
- **Isolated Log Dir**: `-DLogDir=automation\tableau_logs` (eliminates `hyperd_3.log` collision with 3 open user instances).
- **Portability Verification**: `tableau/EpiScope_360_FINAL.twbx` (`2,170,208` bytes, SHA-256 `0DEB494E6B39C9F2...`) copied to `%TEMP%\EpiScope360_PortabilityTest\`, opened cleanly in Tableau Desktop 2026.2 with **zero missing files, zero `D2E8DA72` parser errors, zero `AC0843EA` connection errors**.
- **Live Visual Verification**: All 12 dashboards captured in Presentation Mode (`F7`) to `assets/screenshots/DB_01..DB_12*.png`. Spot-inspected `DB_01`, `DB_06`, `DB_10`, `DB_12`:
  - `DB_01`: `779,835,441` cases, `7,120,217` deaths, `0.91%` CFR, `234` countries/territories, ISO-2 global map, descending Top 15 bar chart (incl. `Türkiye`).
  - `DB_06`: `45,056,221` cases, `533,849` deaths, `1.18%` CFR, Delta/Omicron peaks clearly rendered.
  - `DB_10`: `ARIMA(2,1,2)` highlighted at `MAE = 9,986` vs `Naive = 17,329` tooltip verified.
  - `DB_12`: `12 PASS`, `5 WARN`, `0 FAIL` bar chart, `WHO Reporting Completeness %` heatmap (`SEARO 100% -> 13.7%`, `EMRO -> 0.0%`), 17-row DQ matrix rendered cleanly.
- **Note on Laptop Display**: Desktop canvas is `1440x900` fixed on a `1360x768` physical laptop screen; minor right/bottom scrollbar appears in Presentation Mode on smaller screens, while full canvas renders seamlessly at `1440x900+` and in PDF/export.
