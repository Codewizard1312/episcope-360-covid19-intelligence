# EpiScope 360 — Epidemiological Methodology & Limitations

1. **Reported Cases vs Actual Infections**: Counts represent WHO-reported confirmed cases and do not capture asymptomatic or untested infections.
2. **Reported Case-Fatality Ratio (CFR)**: Zero-safe formula `IF SUM([New_cases]) > 0 THEN SUM([New_deaths]) / SUM([New_cases]) END`. This is NOT the Infection Fatality Rate (IFR), population mortality rate, or individual clinical risk probability.
3. **Missing vs Zero Preservation**: In WHO's weekly dataset, 33,256 `New_cases` entries and 48,841 `New_deaths` entries are blank (unreported). They are preserved strictly as `NULL` rather than filled with `0`.
4. **Negative Retrospective Adjustments**: 18 negative `New_cases` and 13 negative `New_deaths` rows represent official WHO reporting corrections. None are clipped.
5. **Surveillance Completeness Drop**: Weekly country reporting dropped from 93.2% non-null in 2021 (11,630/12,480) to 27.9% in 2026 (3,284/11,760). Post-2023 declines reflect BOTH epidemiological changes AND reduced reporting.
6. **Trend Decline ≠ Clinical Recovery**: WHO global data contains NO patient recovery counts or active clinical case counts. Dashboard 11 explicitly measures percentage decline from each country's historical 4-week rolling peak.
7. **International Conveyances**: 6 `XX*` vessel/conveyance entities (764 cases, 13 deaths) are retained in global totals and flagged (`is_conveyance = TRUE`) for exclusion from country rankings.
8. **No Fabricated Sub-National / Variant / Vaccine Data**: Hospitalization, ICU, vaccination, variant, and Indian state-level datasets are excluded because they are absent from the verified WHO extract.
