-- ============================================================
-- EpiScope 360: 03 Country Analysis & Benchmarking
-- ============================================================

-- Q12: Top 20 countries by cumulative reported cases (excl. conveyances)
SELECT
    Global_Case_Rank,
    Country_code,
    Country,
    WHO_region_clean,
    Latest_Cumulative_Cases,
    Latest_Cumulative_Deaths,
    CFR_Pct,
    Global_Case_Share_Pct,
    Cases_per_100k,
    Deaths_per_100k
FROM country_dim
WHERE NOT is_conveyance
ORDER BY Latest_Cumulative_Cases DESC
LIMIT 20;

-- Q13: Top 20 countries by cumulative reported deaths (excl. conveyances)
SELECT
    Global_Death_Rank,
    Country_code,
    Country,
    WHO_region_clean,
    Latest_Cumulative_Deaths,
    Latest_Cumulative_Cases,
    CFR_Pct,
    Global_Death_Share_Pct,
    Deaths_per_100k
FROM country_dim
WHERE NOT is_conveyance
ORDER BY Latest_Cumulative_Deaths DESC
LIMIT 20;

-- Q14: Top 15 countries by reported CFR (minimum 100,000 cases threshold for stability)
SELECT
    Country_code, Country, WHO_region_clean,
    Latest_Cumulative_Cases, Latest_Cumulative_Deaths, CFR_Pct
FROM country_dim
WHERE NOT is_conveyance AND Latest_Cumulative_Cases >= 100000
ORDER BY CFR_Pct DESC
LIMIT 15;

-- Q15: Top 15 countries by population-normalized cases per 100k (min pop 1,000,000)
SELECT
    Country_code, Country, WHO_region_clean, Population,
    Latest_Cumulative_Cases, Cases_per_100k, Deaths_per_100k
FROM country_dim
WHERE NOT is_conveyance AND Population >= 1000000
ORDER BY Cases_per_100k DESC
LIMIT 15;

-- Q16: Top 15 countries by population-normalized deaths per 100k (min pop 1,000,000)
SELECT
    Country_code, Country, WHO_region_clean, Population,
    Latest_Cumulative_Deaths, Deaths_per_100k, CFR_Pct
FROM country_dim
WHERE NOT is_conveyance AND Population >= 1000000
ORDER BY Deaths_per_100k DESC
LIMIT 15;

-- Q17: Benchmark peer comparison (IN, US, BR, GB, FR, DE, JP, KR)
SELECT
    Country_code, Country, WHO_region_clean,
    Latest_Cumulative_Cases, Latest_Cumulative_Deaths, CFR_Pct,
    Cases_per_100k, Deaths_per_100k, Global_Case_Share_Pct, Global_Death_Share_Pct
FROM country_dim
WHERE Country_code IN ('IN','US','BR','GB','FR','DE','JP','KR')
ORDER BY Latest_Cumulative_Cases DESC;

-- Q18: Countries with largest decline from 4-week rolling peak
SELECT
    Country, WHO_region_clean, Peak_4w_Avg_Cases, Recent_4w_Avg_Cases, Decline_From_Peak_Pct
FROM country_dim
WHERE NOT is_conveyance AND Peak_4w_Avg_Cases >= 1000 AND Recent_4w_Avg_Cases IS NOT NULL
ORDER BY Decline_From_Peak_Pct ASC
LIMIT 15;
