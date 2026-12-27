"""Data quality & WHO dataset integrity tests (EpiScope 360)."""
import json
from pathlib import Path
import pandas as pd

PROC = Path("data/processed")
META = Path("data/metadata/pipeline_metadata.json")

def test_metadata_exists_and_reconciled():
    meta = json.loads(META.read_text(encoding="utf-8"))
    who = meta["sources"]["who_weekly_csv"]
    assert who["row_count"] == 86880
    assert who["total_cases"] == 779835441
    assert who["total_deaths"] == 7120217
    assert who["min_date"] == "2020-01-05"
    assert who["max_date"] == "2026-12-06"
    orig = meta["sources"]["original_hyper"]
    assert orig["row_count"] == 234867
    assert orig["reconciled_cases"] is True
    assert orig["reconciled_deaths"] is True

def test_no_replacement_chars_in_country_stats():
    df = pd.read_csv(PROC / "country_stats.csv")
    assert df["Country"].str.contains("\ufffd", na=False).sum() == 0

def test_dq_checks_zero_failures():
    dq = pd.read_csv(PROC / "data_quality_checks.csv")
    assert len(dq) >= 15
    assert (dq["Status"] == "FAIL").sum() == 0
    assert (dq["Status"] == "PASS").sum() >= 10

def test_india_reconciliation():
    df = pd.read_csv(PROC / "country_stats.csv")
    ind = df[df["Country_code"] == "IN"].iloc[0]
    assert ind["WHO_region_clean"] == "SEARO"
    assert int(ind["Latest_Cumulative_Cases"]) == 45056221
    assert int(ind["Latest_Cumulative_Deaths"]) == 533849
    assert ind["Population"] > 1_400_000_000

def test_world_bank_population_coverage():
    df = pd.read_csv(PROC / "country_stats.csv")
    assert df["Population"].notna().sum() >= 210

def test_conveyances_flagged_and_excluded_from_rank():
    df = pd.read_csv(PROC / "country_stats.csv")
    conv = df[df["is_conveyance"] == True]
    assert len(conv) == 6
    assert conv["Global_Case_Rank"].isna().all()
