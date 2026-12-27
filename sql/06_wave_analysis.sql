-- ============================================================
-- EpiScope 360: 06 Pandemic Wave Analysis
-- ============================================================

-- Q28: All detected global pandemic waves
SELECT Wave_Number, Wave_Label, Start_Date, Peak_Date, End_Date, Duration_Weeks,
       Peak_Weekly_Cases_Raw, Peak_Weekly_Cases_Smoothed, Peak_Weekly_Deaths,
       Wave_Total_Cases, Wave_Total_Deaths, Wave_CFR_Pct, Peak_To_Death_Lag_Weeks
FROM wave_events
WHERE Scope_Type = 'Global'
ORDER BY Wave_Number;

-- Q29: Wave counts and peak intensity by WHO region
SELECT Scope_Name AS WHO_region,
       COUNT(*) AS wave_count,
       MIN(Start_Date) AS first_wave_start,
       MAX(End_Date) AS last_wave_end,
       MAX(Peak_Weekly_Cases_Smoothed) AS highest_peak_cases,
       SUM(Wave_Total_Cases) AS sum_wave_cases
FROM wave_events
WHERE Scope_Type = 'WHO Region'
GROUP BY Scope_Name
ORDER BY highest_peak_cases DESC;

-- Q30: India detected wave timeline
SELECT Wave_Number, Start_Date, Peak_Date, End_Date, Duration_Weeks,
       Peak_Weekly_Cases_Raw, Peak_Weekly_Deaths, Wave_Total_Cases, Wave_Total_Deaths, Wave_CFR_Pct
FROM wave_events
WHERE Scope_Type = 'Country' AND Scope_Name = 'India'
ORDER BY Wave_Number;

-- Q31: Wave detection sensitivity table across prominence thresholds
SELECT * FROM wave_sensitivity ORDER BY Prominence_Threshold_Pct;

-- Q32: Countries with the highest number of detected waves
SELECT Scope_Name AS Country, COUNT(*) AS wave_count, MAX(Duration_Weeks) AS longest_wave_weeks,
       MAX(Peak_Weekly_Cases_Raw) AS peak_weekly_cases
FROM wave_events
WHERE Scope_Type = 'Country'
GROUP BY Scope_Name
ORDER BY wave_count DESC, peak_weekly_cases DESC;
