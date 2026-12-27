# EpiScope 360 — Wave Detection Methodology

- **Algorithm**: `scipy.signal.find_peaks` applied to centered 4-week rolling mean incident case series (`src/analytics.py`).
- **Peak Criteria**:
  - Minimum separation: `distance = 10 weeks`
  - Minimum prominence: `4%` of series peak (Global), `5%` (WHO Regions), `6%` (Top 15 countries incl. India)
- **Wave Boundaries**: Local minima (troughs) between adjacent peaks, trimmed to `>= 10%` of wave peak height.
- **Results**: **97 waves** detected across Global (**6 waves**), 6 WHO regions, and Top 15 countries.
- **Sensitivity Testing**: Validated across prominence thresholds `2%, 4%, 6%, 8%, 12%` (`data/processed/wave_sensitivity.csv`).
- **Disclaimer**: Detected waves are algorithmically derived analytical periods, NOT viral variant identifications.
