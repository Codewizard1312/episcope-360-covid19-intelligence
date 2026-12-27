-- ============================================================
-- EpiScope 360: 04 India COVID-19 Intelligence
-- ============================================================

-- Q19: India lifetime snapshot vs SEARO and Global shares
SELECT
    Country_code, Country, WHO_region_clean,
    Latest_Date, Latest_Cumulative_Cases, Latest_Cumulative_Deaths,
    CFR_Pct, Population, Cases_per_100k, Deaths_per_100k,
    Global_Case_Share_Pct, Global_Death_Share_Pct,
    Regional_Case_Share_Pct, Regional_Death_Share_Pct,
    Peak_Cases_Date, Peak_Weekly_Cases, Peak_Deaths_Date, Peak_Weekly_Deaths
FROM country_dim
WHERE Country_code = 'IN';

-- Q20: India annual reported cases, deaths, CFR, and YoY change
WITH ind_yr AS (
    SELECT Year, SUM(New_cases) AS cases, SUM(New_deaths) AS deaths
    FROM who_weekly
    WHERE Country_code = 'IN'
    GROUP BY Year
)
SELECT
    Year, cases, deaths,
    ROUND(100.0 * deaths / NULLIF(cases, 0), 3) AS cfr_pct,
    ROUND(100.0 * (cases - LAG(cases) OVER (ORDER BY Year)) / NULLIF(LAG(cases) OVER (ORDER BY Year), 0), 2) AS yoy_case_change_pct
FROM ind_yr
ORDER BY Year;

-- Q21: India monthly reporting profile
SELECT
    Year, Month,
    SUM(New_cases) AS monthly_cases,
    SUM(New_deaths) AS monthly_deaths,
    ROUND(100.0 * SUM(New_deaths) / NULLIF(SUM(New_cases), 0), 3) AS monthly_cfr_pct
FROM who_weekly
WHERE Country_code = 'IN'
GROUP BY Year, Month
ORDER BY Year, Month;

-- Q22: India peak 10 reporting weeks
SELECT
    Date_reported, New_cases, New_deaths, Rolling_4w_cases,
    ROUND(100.0 * New_deaths / NULLIF(New_cases, 0), 3) AS wk_cfr_pct
FROM who_weekly
WHERE Country_code = 'IN'
ORDER BY New_cases DESC NULLS LAST
LIMIT 10;

-- Q23: India vs SEARO rest-of-region share by year
WITH searo AS (
    SELECT Year,
           SUM(CASE WHEN Country_code = 'IN' THEN New_cases ELSE 0 END) AS india_cases,
           SUM(New_cases) AS searo_cases,
           SUM(CASE WHEN Country_code = 'IN' THEN New_deaths ELSE 0 END) AS india_deaths,
           SUM(New_deaths) AS searo_deaths
    FROM who_weekly
    WHERE WHO_region_clean = 'SEARO'
    GROUP BY Year
)
SELECT Year, india_cases, searo_cases,
       ROUND(100.0 * india_cases / NULLIF(searo_cases, 0), 2) AS india_share_of_searo_cases_pct,
       india_deaths, searo_deaths,
       ROUND(100.0 * india_deaths / NULLIF(searo_deaths, 0), 2) AS india_share_of_searo_deaths_pct
FROM searo ORDER BY Year;
