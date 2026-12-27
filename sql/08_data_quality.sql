-- ============================================================
-- EpiScope 360: 08 Data Quality & Governance
-- ============================================================

-- Q38: Full programmatic data quality check matrix
SELECT Check_ID, Category, Check_Name, Dataset, Metric_Value, Threshold, Status
FROM data_quality_checks
ORDER BY Check_ID;

-- Q39: DQ status counts summary
SELECT Status, COUNT(*) AS check_count
FROM data_quality_checks
GROUP BY Status
ORDER BY Status;

-- Q40: Annual reporting completeness matrix
SELECT Year,
       SUM(Total_Records) AS total_rows,
       SUM(Cases_Reported_Rows) AS reported_case_rows,
       ROUND(100.0 * SUM(Cases_Reported_Rows) / SUM(Total_Records), 2) AS case_completeness_pct,
       SUM(Deaths_Reported_Rows) AS reported_death_rows,
       ROUND(100.0 * SUM(Deaths_Reported_Rows) / SUM(Total_Records), 2) AS death_completeness_pct,
       SUM(Negative_Case_Adj) AS neg_case_adj,
       SUM(Negative_Death_Adj) AS neg_death_adj
FROM reporting_coverage
GROUP BY Year
ORDER BY Year;

-- Q41: Countries with lowest weekly reporting completeness
SELECT Country_code, Country, WHO_region_clean, Reported_Case_Weeks, Missing_Case_Weeks,
       Case_Completeness_Pct, Death_Completeness_Pct
FROM country_dim
ORDER BY Case_Completeness_Pct ASC, Country ASC
LIMIT 15;

-- Q42: Unmatched World Bank population entities audit
SELECT Country_code, Country, WHO_region_clean, is_conveyance, Latest_Cumulative_Cases
FROM country_dim
WHERE Population IS NULL
ORDER BY Latest_Cumulative_Cases DESC;

-- Q43: Blank WHO_region source entities audit
SELECT Country_code, Country, WHO_region_clean, Latest_Cumulative_Cases, Latest_Cumulative_Deaths
FROM country_dim
WHERE WHO_region_clean = 'Unassigned / Territory'
ORDER BY Latest_Cumulative_Cases DESC;

-- Q44: International conveyances excluded from country rankings
SELECT Country_code, Country, WHO_region_clean, Latest_Cumulative_Cases, Latest_Cumulative_Deaths
FROM country_dim
WHERE is_conveyance = TRUE
ORDER BY Latest_Cumulative_Cases DESC;
