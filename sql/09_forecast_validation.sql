-- ============================================================
-- EpiScope 360: 09 Forecast Model Validation & Comparison
-- ============================================================

-- Q45: Full model benchmark leaderboard across all targets
SELECT Target, Model, Train_Weeks, Test_Weeks, MAE, RMSE, WAPE_Pct, MASE,
       PI_95_Coverage_Pct, RollingCV_MAE_8w, Is_Best_Model
FROM forecast_metrics
ORDER BY Target, MAE ASC;

-- Q46: Winning model per target (chronological holdout MAE)
SELECT Target, Model, Training_Cutoff, Latest_Observation, MAE, RMSE, WAPE_Pct, MASE, PI_95_Coverage_Pct
FROM forecast_metrics
WHERE Is_Best_Model = TRUE
ORDER BY Target;

-- Q47: Experimental 8-week post-cutoff horizon summary
SELECT Target, Model, MIN(Date) AS horizon_start, MAX(Date) AS horizon_end,
       COUNT(*) AS weeks, ROUND(AVG(Value), 1) AS avg_forecast,
       ROUND(MIN(Lower_95), 1) AS min_lower_95, ROUND(MAX(Upper_95), 1) AS max_upper_95
FROM forecast_series
WHERE Split = 'Experimental Forecast'
GROUP BY Target, Model
ORDER BY Target;

-- Q48: Forecast backtest training vs held-out row integrity check
SELECT Target, Split, COUNT(*) AS rows, MIN(Date) AS min_date, MAX(Date) AS max_date
FROM forecast_series
WHERE Model = 'Actual Reported'
GROUP BY Target, Split
ORDER BY Target, Split;
