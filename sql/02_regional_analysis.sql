-- ============================================================
-- EpiScope 360: 02 Regional Analysis (WHO Regions)
-- ============================================================

-- Q07: WHO regional snapshot summary and share of global totals
WITH reg AS (
    SELECT WHO_region_clean, WHO_region_name,
           COUNT(*) AS entities,
           SUM(Latest_Cumulative_Cases) AS cases,
           SUM(Latest_Cumulative_Deaths) AS deaths
    FROM country_dim
    GROUP BY WHO_region_clean, WHO_region_name
)
SELECT
    WHO_region_clean,
    WHO_region_name,
    entities,
    cases,
    deaths,
    ROUND(100.0 * deaths / NULLIF(cases, 0), 3) AS cfr_pct,
    ROUND(100.0 * cases / SUM(cases) OVER (), 2) AS global_case_share_pct,
    ROUND(100.0 * deaths / SUM(deaths) OVER (), 2) AS global_death_share_pct,
    RANK() OVER (ORDER BY cases DESC) AS case_rank
FROM reg
ORDER BY cases DESC;

-- Q08: Regional annual reported cases and deaths
SELECT
    Year,
    WHO_region_clean,
    SUM(New_cases) AS reported_cases,
    SUM(New_deaths) AS reported_deaths,
    ROUND(100.0 * SUM(New_deaths) / NULLIF(SUM(New_cases), 0), 3) AS cfr_pct
FROM who_weekly
GROUP BY Year, WHO_region_clean
ORDER BY Year, reported_cases DESC;

-- Q09: Top 3 countries contributing to each WHO region
WITH ranked AS (
    SELECT
        WHO_region_clean,
        Country,
        Latest_Cumulative_Cases AS cases,
        Regional_Case_Share_Pct,
        ROW_NUMBER() OVER (PARTITION BY WHO_region_clean ORDER BY Latest_Cumulative_Cases DESC) AS rn
    FROM country_dim
    WHERE NOT is_conveyance
)
SELECT * FROM ranked WHERE rn <= 3 ORDER BY WHO_region_clean, rn;

-- Q10: Regional population-normalized burden (matched World Bank countries only)
SELECT
    WHO_region_clean,
    COUNT(Population) AS matched_countries,
    SUM(Population) AS total_population,
    SUM(CASE WHEN Population IS NOT NULL THEN Latest_Cumulative_Cases ELSE 0 END) AS cases_covered,
    ROUND(100000.0 * SUM(CASE WHEN Population IS NOT NULL THEN Latest_Cumulative_Cases ELSE 0 END) / NULLIF(SUM(Population), 0), 1) AS cases_per_100k,
    ROUND(100000.0 * SUM(CASE WHEN Population IS NOT NULL THEN Latest_Cumulative_Deaths ELSE 0 END) / NULLIF(SUM(Population), 0), 1) AS deaths_per_100k
FROM country_dim
WHERE NOT is_conveyance
GROUP BY WHO_region_clean
HAVING SUM(Population) > 0
ORDER BY cases_per_100k DESC;

-- Q11: Regional peak reporting week by cases
WITH reg_wk AS (
    SELECT WHO_region_clean, Date_reported, SUM(New_cases) AS wk_cases,
           ROW_NUMBER() OVER (PARTITION BY WHO_region_clean ORDER BY SUM(New_cases) DESC) AS rn
    FROM who_weekly
    GROUP BY WHO_region_clean, Date_reported
)
SELECT WHO_region_clean, Date_reported AS peak_week, wk_cases AS peak_weekly_cases
FROM reg_wk WHERE rn = 1 ORDER BY wk_cases DESC;
