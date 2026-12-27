"""Epidemiological analytics, wave detection, outlier & correlation analysis."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import find_peaks

def detect_waves_for_series(
    dates: pd.Series, cases: pd.Series, deaths: pd.Series,
    scope_type: str, scope_name: str,
    smooth_window: int = 4, prominence_frac: float = 0.05, min_distance: int = 10,
) -> list[dict]:
    tmp = pd.DataFrame({"dt": pd.to_datetime(dates), "c": cases.fillna(0.0), "d": deaths.fillna(0.0)})
    tmp = tmp.groupby("dt", as_index=False)[["c","d"]].sum().sort_values("dt").reset_index(drop=True)
    if len(tmp) < 16 or tmp["c"].max() <= 0:
        return []
    smooth_c = tmp["c"].rolling(window=smooth_window, center=True, min_periods=1).mean().to_numpy()
    prom = max(float(np.max(smooth_c)) * prominence_frac, 100.0 if scope_type == "Global" else 10.0)
    peaks, _ = find_peaks(smooth_c, prominence=prom, distance=min_distance)
    if len(peaks) == 0:
        peaks = np.array([int(np.argmax(smooth_c))])
    bounds = [0] + [int(peaks[i] + np.argmin(smooth_c[peaks[i]:peaks[i+1]+1])) for i in range(len(peaks)-1)] + [len(tmp)-1]
    events = []
    for idx, pk in enumerate(peaks):
        si, ei = bounds[idx], bounds[idx+1]
        pk_val = float(smooth_c[pk])
        thr = max(pk_val * 0.10, 1.0)
        sl = np.where(smooth_c[si:pk+1] >= thr)[0]
        sr = np.where(smooth_c[pk:ei+1] >= thr)[0]
        es = si + int(sl[0]) if len(sl) else si
        ee = pk + int(sr[-1]) if len(sr) else ei
        ws = tmp.iloc[es:ee+1]
        tc, td = float(ws["c"].sum()), float(ws["d"].sum())
        pdi = int(ws["d"].idxmax())
        events.append({
            "Scope_Type": scope_type, "Scope_Name": scope_name,
            "Wave_Number": idx + 1, "Wave_Label": f"Wave {idx + 1}",
            "Start_Date": tmp.iloc[es]["dt"].date(),
            "Peak_Date": tmp.iloc[pk]["dt"].date(),
            "End_Date": tmp.iloc[ee]["dt"].date(),
            "Duration_Weeks": int(len(ws)),
            "Peak_Weekly_Cases_Raw": float(tmp.iloc[pk]["c"]),
            "Peak_Weekly_Cases_Smoothed": round(pk_val, 1),
            "Peak_Death_Date": tmp.iloc[pdi]["dt"].date(),
            "Peak_Weekly_Deaths": float(tmp.iloc[pdi]["d"]),
            "Wave_Total_Cases": tc, "Wave_Total_Deaths": td,
            "Wave_CFR_Pct": round(100.0 * td / tc, 3) if tc > 0 else np.nan,
            "Avg_Rise_Cases_Per_Week": round(pk_val / max(int(pk - es), 1), 1),
            "Avg_Decline_Cases_Per_Week": round(pk_val / max(int(ee - pk), 1), 1),
            "Peak_To_Death_Lag_Weeks": int(pdi - pk),
            "Methodology": f"find_peaks(smooth={smooth_window}w, prom>={prominence_frac*100:.0f}%, dist>={min_distance}w)",
        })
    return events

def build_wave_events(df_weekly: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    evs = detect_waves_for_series(df_weekly["Date_reported"], df_weekly["New_cases"], df_weekly["New_deaths"], "Global", "Global", prominence_frac=0.04, min_distance=10)
    for reg in sorted(df_weekly["WHO_region_clean"].unique()):
        if reg in ("OTHER", "Unassigned / Territory"): continue
        sub = df_weekly[df_weekly["WHO_region_clean"] == reg]
        evs.extend(detect_waves_for_series(sub["Date_reported"], sub["New_cases"], sub["New_deaths"], "WHO Region", reg, prominence_frac=0.05, min_distance=10))
    latest = df_weekly[df_weekly["is_conveyance"] == False].sort_values("Date_reported").groupby("Country", as_index=False).last().sort_values("Cumulative_cases", ascending=False)
    top_c = latest.head(15)["Country"].tolist()
    if "India" not in top_c: top_c.append("India")
    for ctry in top_c:
        sub = df_weekly[df_weekly["Country"] == ctry]
        evs.extend(detect_waves_for_series(sub["Date_reported"], sub["New_cases"], sub["New_deaths"], "Country", ctry, prominence_frac=0.06, min_distance=10))
    sens = []
    for pf in [0.02, 0.04, 0.06, 0.08, 0.12]:
        se = detect_waves_for_series(df_weekly["Date_reported"], df_weekly["New_cases"], df_weekly["New_deaths"], "Global", "Global", prominence_frac=pf, min_distance=10)
        sens.append({"Prominence_Threshold_Pct": pf*100, "Smooth_Window_Weeks": 4, "Min_Distance_Weeks": 10, "Detected_Wave_Count": len(se), "Max_Wave_Cases": max((e["Wave_Total_Cases"] for e in se), default=0.0)})
    return pd.DataFrame(evs), pd.DataFrame(sens)

def compute_statistical_summary(df_weekly: pd.DataFrame, df_country: pd.DataFrame) -> dict:
    vc = df_country[df_country["is_conveyance"] == False].copy()
    gw = df_weekly.groupby("Date_reported", as_index=False)[["New_cases","New_deaths"]].sum().sort_values("Date_reported").reset_index(drop=True)
    lags = []
    for lag in range(0, 7):
        pair = pd.DataFrame({"c": gw["New_cases"], "d": gw["New_deaths"].shift(-lag)}).dropna()
        pr, pp = stats.pearsonr(pair["c"], pair["d"])
        sr, sp = stats.spearmanr(pair["c"], pair["d"])
        lags.append({"Lag_Weeks": lag, "Pearson_r": round(float(pr),4), "Pearson_p": float(pp), "Spearman_rho": round(float(sr),4), "Spearman_p": float(sp), "N_Weeks": int(len(pair))})
    pos = vc[(vc["Latest_Cumulative_Cases"] > 0) & (vc["Latest_Cumulative_Deaths"] >= 0)]
    pr_raw, pp_raw = stats.pearsonr(pos["Latest_Cumulative_Cases"], pos["Latest_Cumulative_Deaths"])
    sr_raw, sp_raw = stats.spearmanr(pos["Latest_Cumulative_Cases"], pos["Latest_Cumulative_Deaths"])
    pr_log, _ = stats.pearsonr(np.log1p(pos["Latest_Cumulative_Cases"]), np.log1p(pos["Latest_Cumulative_Deaths"]))
    csub = vc[vc["Latest_Cumulative_Cases"] >= 10000]["CFR_Pct"].dropna()
    q1, q3 = float(csub.quantile(0.25)), float(csub.quantile(0.75))
    med = float(csub.median())
    mad = float(np.median(np.abs(csub - med)))
    iqr_hi, iqr_lo = q3 + 1.5*(q3-q1), max(0.0, q1 - 1.5*(q3-q1))
    gpos = gw[gw["New_cases"] > 0]["New_cases"]
    gq1, gq3 = float(gpos.quantile(0.25)), float(gpos.quantile(0.75))
    gmed = float(gpos.median())
    return {
        "country_count_analyzed": int(len(vc)),
        "country_cases_median": float(vc["Latest_Cumulative_Cases"].median()),
        "country_cases_p25": float(vc["Latest_Cumulative_Cases"].quantile(0.25)),
        "country_cases_p75": float(vc["Latest_Cumulative_Cases"].quantile(0.75)),
        "country_cases_p90": float(vc["Latest_Cumulative_Cases"].quantile(0.90)),
        "country_deaths_median": float(vc["Latest_Cumulative_Deaths"].median()),
        "cfr_min_cases_threshold": 10000,
        "cfr_median_pct": round(med, 3), "cfr_mad_pct": round(mad, 3),
        "cfr_iqr_low_pct": round(iqr_lo, 3), "cfr_iqr_high_pct": round(iqr_hi, 3),
        "cfr_outlier_count_iqr": int(((csub > iqr_hi) | (csub < iqr_lo)).sum()),
        "cross_country_pearson_r": round(float(pr_raw), 4), "cross_country_pearson_p": float(pp_raw),
        "cross_country_spearman_rho": round(float(sr_raw), 4), "cross_country_spearman_p": float(sp_raw),
        "cross_country_log_pearson_r": round(float(pr_log), 4),
        "global_weekly_cases_median": gmed, "global_weekly_cases_mad": float(np.median(np.abs(gpos - gmed))),
        "global_weekly_cases_iqr_high": round(gq3 + 1.5*(gq3-gq1), 1),
        "lag_correlations": lags,
        "note": "Correlation does not imply causation. Reporting anomalies reflect surveillance adjustments, not wrongdoing.",
    }
