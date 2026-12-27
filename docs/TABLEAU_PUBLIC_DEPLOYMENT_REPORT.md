# EpiScope 360 — Tableau Public Deployment Report

- **Status**: **BLOCKED (External Interactive Authentication Required)**
- **Reason**: Publishing to Tableau Public from Tableau Desktop 2026.2 requires interactive sign-in / OAuth / MFA to a Tableau Public account via **Server → Tableau Public → Save to Tableau Public...**. No automated headless publishing API or CLI exists for Tableau Public.
- **Data Suitability Pre-Check**: **PASS** — WHO COVID-19 Global Data (CC BY 4.0) and World Bank `SP.POP.TOTL` (CC BY 4.0), zero PII, zero credentials, historical reporting disclosures embedded in every dashboard footer.
- **Completed Free Fallback**:
  1. Verified portable native workbook `tableau/EpiScope_360_FINAL.twbx` published on GitHub for one-click download and Tableau Desktop / Tableau Public Desktop opening.
  2. Live GitHub Pages portfolio showcase featuring actual Tableau Desktop 2026.2 rendered screenshots of all 12 dashboards.
- **To Publish in 60 Seconds**: Open `tableau/EpiScope_360_FINAL.twbx` in Tableau Desktop 2026.2 → sign in via **Server → Tableau Public → Save to Tableau Public As...** → title: `EpiScope 360 — Global COVID-19 & Epidemiological Intelligence`.
