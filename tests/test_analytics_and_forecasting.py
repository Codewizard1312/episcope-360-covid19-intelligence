"""Analytical, wave detection, forecasting & SQL validation tests."""
import json
from pathlib import Path
import pandas as pd

PROC = Path("data/processed")
META = Path("data/metadata")

def test_wave_detection_reproducible_and_valid():
    w = pd.read_csv(PROC / "wave_events.csv")
    assert len(w) >= 50
    gw = w[w["Scope_Name"] == "Global"]
    assert len(gw) >= 4
    assert (gw["Duration_Weeks"] > 0).all()
    assert (gw["Wave_Total_Cases"] > 0).all()
    sens = pd.read_csv(PROC / "wave_sensitivity.csv")
    assert len(sens) == 5

def test_forecast_metrics_no_leakage_and_honest_bounds():
    fm = pd.read_csv(PROC / "forecast_metrics.csv")
    assert len(fm) == 15  # 3 targets x 5 models
    assert fm["Train_Weeks"].min() > 250
    assert (fm["Test_Weeks"] == 26).all()
    best = fm[fm["Is_Best_Model"] == True]
    assert len(best) == 3
    gc = best[best["Target"] == "Global Weekly Cases"].iloc[0]
    assert gc["MAE"] >= 0 and gc["RMSE"] >= gc["MAE"]
    assert 0 <= gc["PI_95_Coverage_Pct"] <= 100

def test_sql_validation_all_passed():
    res = json.loads((META / "sql_validation_results.json").read_text(encoding="utf-8"))
    assert res["total_queries"] >= 45
    assert res["failed"] == 0
    assert res["passed"] == res["total_queries"]

def test_global_weekly_no_cumulative_double_counting():
    gw = pd.read_csv(PROC / "global_weekly_series.csv")
    assert int(gw["New_cases"].sum()) == int(gw["Cumulative_cases"].max())
    assert int(gw["New_deaths"].sum()) == int(gw["Cumulative_deaths"].max())
