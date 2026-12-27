-- ============================================================
-- EpiScope 360: 05 Temporal Analysis (Weekly/Monthly/Rolling)
-- ============================================================

-- Q24: Global monthly cases, deaths, CFR, and MoM growth
WITH monthly AS (
    SELECT Year, Month,
           SUM(New_cases) AS cases,
           SUM(New_deaths) AS deaths
    FROM who_weekly
    GROUP BY Year, Month
)
SELECT
    Year, Month, cases, deaths,
    ROUND(100.0 * deaths / NULLIF(cases, 0), 3) AS cfr_pct,
    ROUND(100.0 * (cases - LAG(cases) OVER (ORDER BY Year, Month)) / NULLIF(LAG(cases) OVER (ORDER BY Year, Month), 0), 2) AS mom_case_change_pct,
    ROUND(100.0 * (deaths - LAG(deaths) OVER (ORDER BY Year, Month)) / NULLIF(LAG(deaths) OVER (ORDER BY Year, Month), 0), 2) AS mom_death_change_pct
FROM monthly
ORDER BY Year, Month;

-- Q25: Global weekly rolling 4-week average and WoW delta
WITH wk AS (
    SELECT Date_reported, SUM(New_cases) AS cases, SUM(New_deaths) AS deaths
    FROM who_weekly GROUP BY Date_reported
)
SELECT
    Date_reported, cases, deaths,
    ROUND(AVG(cases) OVER (ORDER BY Date_reported ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 1) AS roll_4w_cases,
    ROUND(AVG(deaths) OVER (ORDER BY Date_reported ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 1) AS roll_4w_deaths,
    cases - LAG(cases) OVER (ORDER BY Date_reported) AS wow_case_delta
FROM wk
ORDER BY Date_reported DESC
LIMIT 26;

-- Q26: Year-over-year global comparison by calendar month (2020-2026)
SELECT
    Month,
    SUM(CASE WHEN Year = 2020 THEN New_cases ELSE 0 END) AS y2020,
    SUM(CASE WHEN Year = 2021 THEN New_cases ELSE 0 END) AS y2021,
    SUM(CASE WHEN Year = 2022 THEN New_cases ELSE 0 END) AS y2022,
    SUM(CASE WHEN Year = 2023 THEN New_cases ELSE 0 END) AS y2023,
    SUM(CASE WHEN Year = 2024 THEN New_cases ELSE 0 END) AS y2024,
    SUM(CASE WHEN Year = 2025 THEN New_cases ELSE 0 END) AS y2025,
    SUM(CASE WHEN Year = 2026 THEN New_cases ELSE 0 END) AS y2026
FROM who_weekly
GROUP BY Month
ORDER BY Month;

-- Q27: Quarterly global aggregation with cumulative share
WITH qtr AS (
    SELECT Year, ((Month - 1) / 3)::INT + 1 AS Quarter,
           SUM(New_cases) AS cases, SUM(New_deaths) AS deaths
    FROM who_weekly
    GROUP BY Year, Quarter
)
SELECT
    Year, Quarter, cases, deaths,
    SUM(cases) OVER (ORDER BY Year, Quarter) AS running_cases,
    ROUND(100.0 * cases / SUM(cases) OVER (), 2) AS share_of_total_cases_pct
FROM qtr
ORDER BY Year, Quarter;
