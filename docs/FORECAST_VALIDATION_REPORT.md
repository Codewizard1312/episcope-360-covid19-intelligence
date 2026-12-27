# EpiScope 360 — Wave Detection & Forecast Validation Reports

## Wave Detection (`src/analytics.py`)
- Method: `scipy.signal.find_peaks` on centered 4-week rolling mean incident cases.
- Parameters: `min_distance = 10 weeks`, `prominence >= 4%` of series peak (Global), `>= 5%` (WHO Regions), `>= 6%` (Top 15 countries incl. India).
- Boundaries: Local troughs between adjacent peaks, trimmed to `>= 10%` of wave peak height.
- Output: **97 detected waves** across Global (**6 waves**), 6 WHO regions, and Top 15 countries.
- Sensitivity testing completed across `[2%, 4%, 6%, 8%, 12%]` prominence thresholds (`data/processed/wave_sensitivity.csv`).
- Disclaimer: Waves are algorithmically derived analytical periods, NOT viral variant identifications.

## Historical Forecasting Experiment (`src/forecasting.py`)
- Split: Strict chronological `336 train weeks / 26 held-out test weeks` (Training cutoff: `2026-06-07`, Latest observation: `2026-12-06`). Zero future-data leakage.
- Cross-validation: 3-fold rolling-origin CV (8-week horizon).
- Models evaluated: Naive, Seasonal Naive (52w), Moving Average (4w), Holt Damped Exponential Smoothing, ARIMA(2,1,2).

| Target | Best Model (Holdout MAE) | MAE | RMSE | WAPE (%) | MASE | 95% PI Coverage |
|--------|--------------------------|-----|------|----------|------|-----------------|
| Global Weekly Cases | ARIMA(2,1,2) | 9,986.00 | 18,766.73 | 46.42% | 0.021 | 100.0% |
| Global Weekly Deaths | Moving Average (4w) | 95.08 | 126.60 | 58.37% | 0.044 | 100.0% |
| India Weekly Cases | Naive* | 0.00 | 0.00 | N/A | 0.000 | 100.0% |

*Honest Disclosure: India reported all-zero/unreported weekly cases during the final 26-week test window; therefore WAPE is undefined and this result reflects reporting quiescence rather than predictive skill. Forecasts are strictly historical modeling experiments — NOT clinical or real-time public-health predictions.
