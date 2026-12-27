-- ============================================================
-- EpiScope 360: 01 Global Analysis (DuckDB SQL)
-- ============================================================

-- Q01: Global snapshot totals (latest observation per country — avoids cumulative double-counting)
WITH latest_country AS (
    SELECT * FROM who_weekly WHERE Is_latest_snapshot = TRUE
)
SELECT
    MAX(Date_reported) AS latest_date,
    COUNT(*) AS total_entities,
    SUM(CASE WHEN NOT is_conveyance THEN 1 ELSE 0 END) AS countries_excl_conveyances,
    SUM(Cumulative_cases) AS total_reported_cases,
    SUM(Cumulative_deaths) AS total_reported_deaths,
    ROUND(100.0 * SUM(Cumulative_deaths) / NULLIF(SUM(Cumulative_cases), 0), 4) AS reported_cfr_pct
FROM latest_country;

-- Q02: Global weekly incident totals vs cumulative reconciliation check
SELECT
    SUM(New_cases) AS sum_weekly_new_cases,
    SUM(New_deaths) AS sum_weekly_new_deaths,
    (SELECT SUM(Cumulative_cases) FROM who_weekly WHERE Is_latest_snapshot) AS latest_cum_cases,
    (SELECT SUM(Cumulative_deaths) FROM who_weekly WHERE Is_latest_snapshot) AS latest_cum_deaths,
    (SELECT SUM(Cumulative_cases) FROM who_weekly WHERE Is_latest_snapshot) - SUM(New_cases) AS cases_diff,
    (SELECT SUM(Cumulative_deaths) FROM who_weekly WHERE Is_latest_snapshot) - SUM(New_deaths) AS deaths_diff
FROM who_weekly;

-- Q03: Annual global reported cases, deaths, CFR, and reporting completeness
SELECT
    Year,
    COUNT(DISTINCT Date_reported) AS weeks_observed,
    SUM(New_cases) AS reported_cases,
    SUM(New_deaths) AS reported_deaths,
    ROUND(100.0 * SUM(New_deaths) / NULLIF(SUM(New_cases), 0), 4) AS cfr_pct,
    ROUND(100.0 * SUM(CASE WHEN New_cases IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 2) AS case_reporting_pct,
    ROUND(100.0 * SUM(CASE WHEN New_deaths IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 2) AS death_reporting_pct
FROM who_weekly
GROUP BY Year
ORDER BY Year;

-- Q04: Global peak reporting weeks (Top 10 weeks by New_cases)
WITH weekly AS (
    SELECT Date_reported, SUM(New_cases) AS cases, SUM(New_deaths) AS deaths
    FROM who_weekly
    GROUP BY Date_reported
)
SELECT
    Date_reported,
    cases,
    deaths,
    RANK() OVER (ORDER BY cases DESC) AS peak_case_rank
FROM weekly
ORDER BY cases DESC
LIMIT 10;

-- Q05: Global peak reporting weeks (Top 10 weeks by New_deaths)
WITH weekly AS (
    SELECT Date_reported, SUM(New_cases) AS cases, SUM(New_deaths) AS deaths
    FROM who_weekly
    GROUP BY Date_reported
)
SELECT
    Date_reported,
    cases,
    deaths,
    RANK() OVER (ORDER BY deaths DESC) AS peak_death_rank
FROM weekly
ORDER BY deaths DESC
LIMIT 10;

-- Q06: Global recent 4-week vs prior 4-week comparison
WITH weekly AS (
    SELECT Date_reported, SUM(New_cases) AS cases, SUM(New_deaths) AS deaths,
           ROW_NUMBER() OVER (ORDER BY Date_reported DESC) AS rn
    FROM who_weekly
    GROUP BY Date_reported
)
SELECT
    SUM(CASE WHEN rn BETWEEN 1 AND 4 THEN cases ELSE 0 END) AS last_4w_cases,
    SUM(CASE WHEN rn BETWEEN 5 AND 8 THEN cases ELSE 0 END) AS prev_4w_cases,
    ROUND(100.0 * (SUM(CASE WHEN rn BETWEEN 1 AND 4 THEN cases ELSE 0 END) - SUM(CASE WHEN rn BETWEEN 5 AND 8 THEN cases ELSE 0 END))
          / NULLIF(SUM(CASE WHEN rn BETWEEN 5 AND 8 THEN cases ELSE 0 END), 0), 2) AS cases_change_pct,
    SUM(CASE WHEN rn BETWEEN 1 AND 4 THEN deaths ELSE 0 END) AS last_4w_deaths,
    SUM(CASE WHEN rn BETWEEN 5 AND 8 THEN deaths ELSE 0 END) AS prev_4w_deaths
FROM weekly
WHERE rn <= 8;
