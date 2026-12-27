-- ============================================================
-- EpiScope 360: 07 Statistical & Anomaly Analysis
-- ============================================================

-- Q33: Cross-country descriptive quartiles for cases, deaths, and CFR (>=10k cases)
SELECT
    COUNT(*) AS n_countries,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY Latest_Cumulative_Cases) AS cases_p25,
    MEDIAN(Latest_Cumulative_Cases) AS cases_median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY Latest_Cumulative_Cases) AS cases_p75,
    MEDIAN(Latest_Cumulative_Deaths) AS deaths_median,
    ROUND(MEDIAN(CASE WHEN Latest_Cumulative_Cases >= 10000 THEN CFR_Pct END), 3) AS cfr_median_pct_10k
FROM country_dim
WHERE NOT is_conveyance;

-- Q34: IQR outliers on Reported Case-Fatality Ratio (>= 10,000 cases)
SELECT Country_code, Country, WHO_region_clean, Latest_Cumulative_Cases, Latest_Cumulative_Deaths,
       CFR_Pct, CFR_Robust_Z, CFR_Outlier_Flag
FROM country_dim
WHERE NOT is_conveyance AND CFR_Outlier_Flag = 'IQR Outlier'
ORDER BY CFR_Pct DESC;

-- Q35: Largest negative weekly case adjustments (preserved official WHO corrections)
SELECT Date_reported, Country_code, Country, WHO_region_clean, New_cases, Cumulative_cases
FROM who_weekly
WHERE New_cases < 0
ORDER BY New_cases ASC
LIMIT 15;

-- Q36: Largest negative weekly death adjustments (preserved official WHO corrections)
SELECT Date_reported, Country_code, Country, WHO_region_clean, New_deaths, Cumulative_deaths
FROM who_weekly
WHERE New_deaths < 0
ORDER BY New_deaths ASC
LIMIT 15;

-- Q37: Regional CFR distribution summary (>= 10k cases)
SELECT WHO_region_clean,
       COUNT(*) AS n_countries,
       ROUND(MIN(CFR_Pct), 3) AS min_cfr,
       ROUND(MEDIAN(CFR_Pct), 3) AS median_cfr,
       ROUND(MAX(CFR_Pct), 3) AS max_cfr
FROM country_dim
WHERE NOT is_conveyance AND Latest_Cumulative_Cases >= 10000
GROUP BY WHO_region_clean
ORDER BY median_cfr DESC;
