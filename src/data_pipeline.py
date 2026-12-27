"""Reproducible end-to-end ETL, enrichment, analytics & Hyper build pipeline for EpiScope 360."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.analytics import build_wave_events, compute_statistical_summary
from src.data_quality import run_data_quality_checks
from src.forecasting import run_forecasting_suite
from src.hyper_reader import inspect_hyper, read_hyper_table, write_dataframe_to_hyper

RAW_WHO_CSV = Path("data/raw/WHO-COVID-19-global-data_official_latest.csv")
RAW_WB_JSON = Path("data/raw/world_bank_sp_pop_totl_2020_2025.json")
ORIG_HYPER = Path("WHO-COVID-19-global-data.hyper")
PROC_DIR = Path("data/processed")
META_DIR = Path("data/metadata")

# Verified UTF-8 repair mapping for upstream U+FFFD replacement chars in WHO CSV
ENCODING_REPAIRS = {
    "BL": "Saint Barth\u00e9lemy",
    "CW": "Cura\u00e7ao",
    "CI": "C\u00f4te d'Ivoire",
    "RE": "R\u00e9union",
    "TR": "T\u00fcrkiye",
}

WHO_REGION_NAMES = {
    "EURO": "Europe (EURO)",
    "AMRO": "Americas (AMRO)",
    "WPRO": "Western Pacific (WPRO)",
    "SEARO": "South-East Asia (SEARO)",
    "EMRO": "Eastern Mediterranean (EMRO)",
    "AFRO": "Africa (AFRO)",
    "OTHER": "International Conveyances (OTHER)",
    "Unassigned / Territory": "Unassigned Territories",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def inspect_original_hyper() -> dict:
    info = inspect_hyper(ORIG_HYPER)
    df_orig = read_hyper_table(ORIG_HYPER)
    dates = pd.to_datetime(df_orig["Date_reported"].astype(str))
    df_orig["_dt"] = dates
    latest = df_orig.sort_values("_dt").groupby("Country", as_index=False).last()
    snc = int(df_orig["New_cases"].sum())
    lcc = int(latest["Cumulative_cases"].sum())
    snd = int(df_orig["New_deaths"].sum())
    lcd = int(latest["Cumulative_deaths"].sum())
    ind = latest[latest["Country_code"] == "IN"]
    return {
        "file": ORIG_HYPER.name,
        "sha256": sha256_file(ORIG_HYPER),
        "size_bytes": ORIG_HYPER.stat().st_size,
        "row_count": int(len(df_orig)),
        "distinct_countries": int(df_orig["Country"].nunique()),
        "min_date": str(dates.min().date()),
        "max_date": str(dates.max().date()),
        "unique_dates": int(dates.nunique()),
        "cadence": "Daily (1-day interval)",
        "total_cases": snc,
        "total_deaths": snd,
        "reconciled_cases": (snc == lcc),
        "reconciled_deaths": (snd == lcd),
        "negative_new_cases": int((df_orig["New_cases"] < 0).sum()),
        "negative_new_deaths": int((df_orig["New_deaths"] < 0).sum()),
        "zero_new_cases": int((df_orig["New_cases"] == 0).sum()),
        "india_cases": int(ind["Cumulative_cases"].iloc[0]) if len(ind) else None,
        "india_deaths": int(ind["Cumulative_deaths"].iloc[0]) if len(ind) else None,
        "schema_info": info["schemas"],
    }


def load_population_lookup() -> pd.DataFrame:
    raw = json.loads(RAW_WB_JSON.read_text(encoding="utf-8"))
    rows = []
    for rec in raw[1]:
        if rec.get("value") is not None:
            rows.append(
                {
                    "Country_code": rec["country"]["id"],
                    "ISO3_code": rec["countryiso3code"],
                    "Year": int(rec["date"]),
                    "Population": float(rec["value"]),
                }
            )
    pop_df = pd.DataFrame(rows)
    return pop_df


def build_weekly_dataset(pop_df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    df = pd.read_csv(RAW_WHO_CSV, encoding="utf-8", keep_default_na=False)
    encoding_fixes = 0
    for code, fixed_name in ENCODING_REPAIRS.items():
        mask = (df["Country_code"] == code) & (df["Country"].str.contains("\ufffd", na=False))
        if mask.any():
            df.loc[mask, "Country"] = fixed_name
            encoding_fixes += 1

    # Preserve exact raw NULL vs 0 semantics (never silently fill blanks with 0!)
    for c in ["New_cases", "New_deaths", "Cumulative_cases", "Cumulative_deaths"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["Date_reported"] = pd.to_datetime(df["Date_reported"]).dt.date
    df["Year"] = pd.to_datetime(df["Date_reported"]).dt.year
    df["Month"] = pd.to_datetime(df["Date_reported"]).dt.month
    df["WHO_region_clean"] = df["WHO_region"].replace("", "Unassigned / Territory")
    df["WHO_region_name"] = df["WHO_region_clean"].map(WHO_REGION_NAMES).fillna(df["WHO_region_clean"])
    df["is_conveyance"] = (df["WHO_region"] == "OTHER") | (df["Country_code"].str.startswith("XX"))

    df["is_missing_new_cases"] = df["New_cases"].isna()
    df["is_missing_new_deaths"] = df["New_deaths"].isna()
    df["is_negative_cases_adj"] = df["New_cases"] < 0
    df["is_negative_deaths_adj"] = df["New_deaths"] < 0

    def _status(row):
        v = row["New_cases"]
        if pd.isna(v):
            return "Missing / Unreported"
        if v < 0:
            return "Negative Adjustment"
        if v == 0:
            return "Zero Reported"
        return "Positive Reported"

    df["Reporting_status"] = df.apply(_status, axis=1)

    # Merge year-matched World Bank population (fallback to latest WB year 2025 for 2026)
    latest_pop = pop_df.sort_values("Year").groupby("Country_code", as_index=False).last()
    latest_pop = latest_pop.rename(columns={"Population": "Pop_latest", "Year": "Pop_latest_year", "ISO3_code": "ISO3_latest"})
    pop_yr = pop_df.rename(columns={"Population": "Pop_yr", "ISO3_code": "ISO3_yr"})

    df = df.merge(pop_yr[["Country_code", "Year", "Pop_yr", "ISO3_yr"]], on=["Country_code", "Year"], how="left")
    df = df.merge(latest_pop[["Country_code", "Pop_latest", "Pop_latest_year", "ISO3_latest"]], on="Country_code", how="left")
    df["Population"] = df["Pop_yr"].combine_first(df["Pop_latest"])
    df["Population_year"] = np.where(df["Pop_yr"].notna(), df["Year"], np.where(df["Pop_latest"].notna(), df["Pop_latest_year"], np.nan))
    df["ISO3_code"] = df["ISO3_yr"].combine_first(df["ISO3_latest"])
    df = df.drop(columns=["Pop_yr", "Pop_latest", "Pop_latest_year", "ISO3_yr", "ISO3_latest"])

    # Population-normalized rates (per 100,000) — NULL when Population missing
    valid_pop = df["Population"].notna() & (df["Population"] > 0)
    df["Cases_per_100k"] = np.where(valid_pop & df["New_cases"].notna(), (df["New_cases"] / df["Population"]) * 100000.0, np.nan)
    df["Deaths_per_100k"] = np.where(valid_pop & df["New_deaths"].notna(), (df["New_deaths"] / df["Population"]) * 100000.0, np.nan)
    df["Cumulative_cases_per_100k"] = np.where(valid_pop, (df["Cumulative_cases"] / df["Population"]) * 100000.0, np.nan)
    df["Cumulative_deaths_per_100k"] = np.where(valid_pop, (df["Cumulative_deaths"] / df["Population"]) * 100000.0, np.nan)

    # Sort chronologically per country for rolling metrics & lag features
    df = df.sort_values(["Country", "Date_reported"]).reset_index(drop=True)
    df["Rolling_4w_cases"] = df.groupby("Country")["New_cases"].transform(lambda s: s.rolling(4, min_periods=1).mean())
    df["Rolling_4w_deaths"] = df.groupby("Country")["New_deaths"].transform(lambda s: s.rolling(4, min_periods=1).mean())
    df["Prev_year_new_cases"] = df.groupby("Country")["New_cases"].shift(52)

    # Latest snapshot flag (CRITICAL to prevent cumulative double-counting!)
    max_dt = df["Date_reported"].max()
    df["Is_latest_snapshot"] = df["Date_reported"] == max_dt

    return df, encoding_fixes


def build_country_summary(df: pd.DataFrame) -> pd.DataFrame:
    df_s = df.sort_values(["Country", "Date_reported"])
    global_cases = float(df_s[df_s["Is_latest_snapshot"]]["Cumulative_cases"].sum())
    global_deaths = float(df_s[df_s["Is_latest_snapshot"]]["Cumulative_deaths"].sum())
    reg_totals = df_s[df_s["Is_latest_snapshot"]].groupby("WHO_region_clean")[["Cumulative_cases", "Cumulative_deaths"]].sum()

    rows = []
    for ctry, grp in df_s.groupby("Country"):
        last = grp.iloc[-1]
        cc = float(last["Cumulative_cases"])
        cd = float(last["Cumulative_deaths"])
        pop = float(last["Population"]) if pd.notna(last["Population"]) else np.nan
        reg = last["WHO_region_clean"]
        reg_c = float(reg_totals.loc[reg, "Cumulative_cases"])
        reg_d = float(reg_totals.loc[reg, "Cumulative_deaths"])

        peak_c_row = grp.loc[grp["New_cases"].fillna(-1).idxmax()]
        peak_d_row = grp.loc[grp["New_deaths"].fillna(-1).idxmax()]
        last_4w = grp.tail(4)["New_cases"].sum(skipna=True)
        prev_4w = grp.iloc[-8:-4]["New_cases"].sum(skipna=True) if len(grp) >= 8 else np.nan
        recent_change_pct = (100.0 * (last_4w - prev_4w) / prev_4w) if (pd.notna(prev_4w) and prev_4w > 0) else np.nan

        peak_4w_cases = float(grp["Rolling_4w_cases"].max()) if grp["Rolling_4w_cases"].notna().any() else 0.0
        latest_4w_cases = float(grp.tail(4)["New_cases"].mean()) if grp.tail(4)["New_cases"].notna().any() else np.nan
        decline_from_peak_pct = (
            100.0 * (latest_4w_cases - peak_4w_cases) / peak_4w_cases
            if (pd.notna(latest_4w_cases) and peak_4w_cases > 0)
            else np.nan
        )

        rows.append(
            {
                "Country_code": last["Country_code"],
                "ISO3_code": last["ISO3_code"] if pd.notna(last["ISO3_code"]) else None,
                "Country": ctry,
                "WHO_region_clean": reg,
                "WHO_region_name": last["WHO_region_name"],
                "is_conveyance": bool(last["is_conveyance"]),
                "Latest_Date": last["Date_reported"],
                "Latest_Cumulative_Cases": cc,
                "Latest_Cumulative_Deaths": cd,
                "CFR_Pct": round(100.0 * cd / cc, 4) if cc > 0 else np.nan,
                "Population": pop,
                "Cases_per_100k": round(100000.0 * cc / pop, 2) if (pd.notna(pop) and pop > 0) else np.nan,
                "Deaths_per_100k": round(100000.0 * cd / pop, 2) if (pd.notna(pop) and pop > 0) else np.nan,
                "Global_Case_Share_Pct": round(100.0 * cc / global_cases, 4) if global_cases > 0 else 0.0,
                "Global_Death_Share_Pct": round(100.0 * cd / global_deaths, 4) if global_deaths > 0 else 0.0,
                "Regional_Case_Share_Pct": round(100.0 * cc / reg_c, 4) if reg_c > 0 else 0.0,
                "Regional_Death_Share_Pct": round(100.0 * cd / reg_d, 4) if reg_d > 0 else 0.0,
                "Peak_Weekly_Cases": float(peak_c_row["New_cases"]) if pd.notna(peak_c_row["New_cases"]) else 0.0,
                "Peak_Cases_Date": peak_c_row["Date_reported"],
                "Peak_Weekly_Deaths": float(peak_d_row["New_deaths"]) if pd.notna(peak_d_row["New_deaths"]) else 0.0,
                "Peak_Deaths_Date": peak_d_row["Date_reported"],
                "Peak_4w_Avg_Cases": round(peak_4w_cases, 2),
                "Recent_4w_Avg_Cases": round(latest_4w_cases, 2) if pd.notna(latest_4w_cases) else np.nan,
                "Decline_From_Peak_Pct": round(decline_from_peak_pct, 2) if pd.notna(decline_from_peak_pct) else np.nan,
                "Last_4w_Cases": float(last_4w),
                "Prev_4w_Cases": float(prev_4w) if pd.notna(prev_4w) else np.nan,
                "Recent_4w_Change_Pct": round(recent_change_pct, 2) if pd.notna(recent_change_pct) else np.nan,
                "Total_Weeks": int(len(grp)),
                "Reported_Case_Weeks": int(grp["New_cases"].notna().sum()),
                "Reported_Death_Weeks": int(grp["New_deaths"].notna().sum()),
                "Missing_Case_Weeks": int(grp["New_cases"].isna().sum()),
                "Negative_Case_Adj_Count": int((grp["New_cases"] < 0).sum()),
                "Negative_Death_Adj_Count": int((grp["New_deaths"] < 0).sum()),
                "Case_Completeness_Pct": round(100.0 * grp["New_cases"].notna().mean(), 2),
                "Death_Completeness_Pct": round(100.0 * grp["New_deaths"].notna().mean(), 2),
            }
        )

    cdf = pd.DataFrame(rows)
    # Country ranking excluding international conveyances
    cdf["Global_Case_Rank"] = np.nan
    non_conv = cdf["is_conveyance"] == False
    cdf.loc[non_conv, "Global_Case_Rank"] = cdf.loc[non_conv, "Latest_Cumulative_Cases"].rank(ascending=False, method="min")
    cdf["Global_Death_Rank"] = np.nan
    cdf.loc[non_conv, "Global_Death_Rank"] = cdf.loc[non_conv, "Latest_Cumulative_Deaths"].rank(ascending=False, method="min")

    # IQR outlier flag on CFR (countries with >= 10,000 cases)
    cfr_valid = cdf.loc[non_conv & (cdf["Latest_Cumulative_Cases"] >= 10000), "CFR_Pct"].dropna()
    q1, q3 = float(cfr_valid.quantile(0.25)), float(cfr_valid.quantile(0.75))
    iqr_hi, iqr_lo = q3 + 1.5 * (q3 - q1), max(0.0, q1 - 1.5 * (q3 - q1))
    med = float(cfr_valid.median())
    mad = float(np.median(np.abs(cfr_valid - med)))
    cdf["CFR_Robust_Z"] = np.where(mad > 0, np.round(0.6745 * (cdf["CFR_Pct"] - med) / mad, 3), np.nan)
    cdf["CFR_Outlier_Flag"] = np.where(
        cdf["Latest_Cumulative_Cases"] < 10000,
        "Below 10k Threshold",
        np.where((cdf["CFR_Pct"] > iqr_hi) | (cdf["CFR_Pct"] < iqr_lo), "IQR Outlier", "Within IQR"),
    )
    return cdf


def main():
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    META_DIR.mkdir(parents=True, exist_ok=True)

    print("1/6 Inspecting original Hyper snapshot...")
    orig_summary = inspect_original_hyper()

    print("2/6 Loading World Bank population & building enriched WHO weekly dataset...")
    pop_df = load_population_lookup()
    df_weekly, enc_fixes = build_weekly_dataset(pop_df)

    print("3/6 Building country summary & wave detection...")
    df_country = build_country_summary(df_weekly)
    df_waves, df_wave_sens = build_wave_events(df_weekly)
    stat_summary = compute_statistical_summary(df_weekly, df_country)

    print("4/6 Running chronological forecasting experiment (no leakage)...")
    df_fc_series, df_fc_metrics = run_forecasting_suite(df_weekly)

    print("5/6 Running programmatic data quality checks...")
    df_dq, df_cov = run_data_quality_checks(df_weekly, df_country, orig_summary, encoding_fixes_count=enc_fixes)

    print("6/6 Writing DuckDB, Tableau Hyper extracts & CSV/JSON artifacts...")
    db_path = PROC_DIR / "episcope360.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    con.register("t_weekly", df_weekly)
    con.register("t_country", df_country)
    con.register("t_waves", df_waves)
    con.register("t_wave_sens", df_wave_sens)
    con.register("t_fc_series", df_fc_series)
    con.register("t_fc_metrics", df_fc_metrics)
    con.register("t_dq", df_dq)
    con.register("t_cov", df_cov)
    con.execute("CREATE TABLE who_weekly AS SELECT * FROM t_weekly")
    con.execute("CREATE TABLE country_dim AS SELECT * FROM t_country")
    con.execute("CREATE TABLE wave_events AS SELECT * FROM t_waves")
    con.execute("CREATE TABLE wave_sensitivity AS SELECT * FROM t_wave_sens")
    con.execute("CREATE TABLE forecast_series AS SELECT * FROM t_fc_series")
    con.execute("CREATE TABLE forecast_metrics AS SELECT * FROM t_fc_metrics")
    con.execute("CREATE TABLE data_quality_checks AS SELECT * FROM t_dq")
    con.execute("CREATE TABLE reporting_coverage AS SELECT * FROM t_cov")
    con.close()

    # Write Hyper extracts for Tableau Desktop
    hyper_manifests = {}
    hyper_manifests["who_weekly"] = write_dataframe_to_hyper(
        df_weekly, PROC_DIR / "episcope360_who_weekly.hyper",
        date_cols=["Date_reported"],
        int_cols=["Cumulative_cases", "Cumulative_deaths", "Year", "Month"],
        float_cols=["New_cases", "New_deaths", "Population", "Population_year", "Cases_per_100k",
                    "Deaths_per_100k", "Cumulative_cases_per_100k", "Cumulative_deaths_per_100k",
                    "Rolling_4w_cases", "Rolling_4w_deaths", "Prev_year_new_cases"],
        bool_cols=["is_conveyance", "is_missing_new_cases", "is_missing_new_deaths",
                   "is_negative_cases_adj", "is_negative_deaths_adj", "Is_latest_snapshot"],
    )
    hyper_manifests["country_stats"] = write_dataframe_to_hyper(
        df_country, PROC_DIR / "episcope360_country_stats.hyper",
        date_cols=["Latest_Date", "Peak_Cases_Date", "Peak_Deaths_Date"],
        bool_cols=["is_conveyance"],
    )
    hyper_manifests["waves"] = write_dataframe_to_hyper(
        df_waves, PROC_DIR / "episcope360_waves.hyper",
        date_cols=["Start_Date", "Peak_Date", "End_Date", "Peak_Death_Date"],
    )
    hyper_manifests["forecasts"] = write_dataframe_to_hyper(
        df_fc_series, PROC_DIR / "episcope360_forecasts.hyper",
        date_cols=["Date", "Training_Cutoff"],
    )
    hyper_manifests["forecast_metrics"] = write_dataframe_to_hyper(
        df_fc_metrics, PROC_DIR / "episcope360_forecast_metrics.hyper",
        date_cols=["Training_Cutoff", "Latest_Observation"],
        bool_cols=["Is_Best_Model"],
    )
    hyper_manifests["data_quality"] = write_dataframe_to_hyper(
        df_dq, PROC_DIR / "episcope360_data_quality.hyper",
    )
    hyper_manifests["reporting_coverage"] = write_dataframe_to_hyper(
        df_cov, PROC_DIR / "episcope360_reporting_coverage.hyper",
    )

    # Compact CSV exports for transparency & CI
    df_country.to_csv(PROC_DIR / "country_stats.csv", index=False)
    df_waves.to_csv(PROC_DIR / "wave_events.csv", index=False)
    df_wave_sens.to_csv(PROC_DIR / "wave_sensitivity.csv", index=False)
    df_fc_metrics.to_csv(PROC_DIR / "forecast_metrics.csv", index=False)
    df_dq.to_csv(PROC_DIR / "data_quality_checks.csv", index=False)
    df_cov.to_csv(PROC_DIR / "reporting_coverage.csv", index=False)
    # Also small global weekly CSV fixture for CI tests
    gw = df_weekly.groupby("Date_reported", as_index=False).agg(
        New_cases=("New_cases", "sum"), New_deaths=("New_deaths", "sum"),
        Cumulative_cases=("Cumulative_cases", "sum"), Cumulative_deaths=("Cumulative_deaths", "sum"),
        Reporting_countries=("New_cases", lambda s: int(s.notna().sum())),
    )
    gw.to_csv(PROC_DIR / "global_weekly_series.csv", index=False)

    # Save metadata JSON
    dq_counts = df_dq["Status"].value_counts().to_dict()
    meta = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "original_hyper": orig_summary,
            "who_weekly_csv": {
                "url": "https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-data.csv",
                "license": "CC BY 4.0 (World Health Organization)",
                "local_path": str(RAW_WHO_CSV),
                "sha256": sha256_file(RAW_WHO_CSV),
                "size_bytes": RAW_WHO_CSV.stat().st_size,
                "row_count": int(len(df_weekly)),
                "distinct_entities": int(df_weekly["Country"].nunique()),
                "distinct_countries_excl_conveyances": int(df_country[df_country["is_conveyance"] == False]["Country"].nunique()),
                "min_date": str(df_weekly["Date_reported"].min()),
                "max_date": str(df_weekly["Date_reported"].max()),
                "unique_dates": int(df_weekly["Date_reported"].nunique()),
                "total_cases": int(df_country["Latest_Cumulative_Cases"].sum()),
                "total_deaths": int(df_country["Latest_Cumulative_Deaths"].sum()),
                "global_cfr_pct": round(100.0 * df_country["Latest_Cumulative_Deaths"].sum() / df_country["Latest_Cumulative_Cases"].sum(), 4),
                "encoding_fixes_applied": ENCODING_REPAIRS,
            },
            "world_bank_population": {
                "url": "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=2020:2025&format=json&per_page=2000",
                "license": "CC BY 4.0 (World Bank)",
                "matched_entities": int(df_country["Population"].notna().sum()),
                "unmatched_entities": int(df_country["Population"].isna().sum()),
            },
        },
        "dq_summary": dq_counts,
        "wave_count_total": int(len(df_waves)),
        "wave_count_global": int((df_waves["Scope_Name"] == "Global").sum()),
        "statistical_summary": stat_summary,
        "hyper_extracts": hyper_manifests,
        "duckdb_path": str(db_path),
        "duckdb_size_bytes": db_path.stat().st_size,
    }
    (META_DIR / "pipeline_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")

    print("\n=== PIPELINE COMPLETE ===")
    print(f"WHO Weekly rows: {len(df_weekly):,} | Date range: {df_weekly['Date_reported'].min()} -> {df_weekly['Date_reported'].max()}")
    print(f"Global Cases: {int(df_country['Latest_Cumulative_Cases'].sum()):,} | Deaths: {int(df_country['Latest_Cumulative_Deaths'].sum()):,} | CFR: {meta['sources']['who_weekly_csv']['global_cfr_pct']:.3f}%")
    print(f"DQ Summary: {dq_counts}")
    print(f"Waves detected: {len(df_waves)} (Global: {meta['wave_count_global']})")
    print(f"Best forecast models:")
    print(df_fc_metrics[df_fc_metrics["Is_Best_Model"]][["Target","Model","MAE","RMSE","WAPE_Pct","MASE","PI_95_Coverage_Pct"]].to_string(index=False))
    print(f"DuckDB size: {db_path.stat().st_size:,} bytes")
    for k, v in hyper_manifests.items():
        print(f"  Hyper [{k}]: {v['row_count']:,} rows, {v['size_bytes']:,} bytes")


if __name__ == "__main__":
    main()
