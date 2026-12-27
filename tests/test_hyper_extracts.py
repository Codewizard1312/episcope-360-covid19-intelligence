"""Tableau Hyper extract existence, schema, and checksum preservation tests."""
import hashlib, json
from pathlib import Path

EXPECTED_HYPERS = [
    "episcope360_who_weekly.hyper",
    "episcope360_country_stats.hyper",
    "episcope360_waves.hyper",
    "episcope360_forecasts.hyper",
    "episcope360_forecast_metrics.hyper",
    "episcope360_data_quality.hyper",
    "episcope360_reporting_coverage.hyper",
]

def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def test_original_files_preserved_by_checksum():
    manifest = json.loads(Path("automation/artifact_manifest.json").read_text(encoding="utf-8"))
    for item in manifest["original_artifacts"]:
        p = Path(item["file"])
        assert p.exists(), f"Original missing: {p}"
        assert _sha256(p) == item["sha256"], f"Original modified: {p}"

def test_derived_hypers_exist_and_nonempty():
    proc = Path("data/processed")
    for fname in EXPECTED_HYPERS:
        fp = proc / fname
        assert fp.exists(), f"Missing Hyper: {fp}"
        assert fp.stat().st_size > 16384, f"Hyper too small: {fp}"

def test_hyper_metadata_row_counts():
    meta = json.loads(Path("data/metadata/pipeline_metadata.json").read_text(encoding="utf-8"))
    hx = meta["hyper_extracts"]
    assert hx["who_weekly"]["row_count"] == 86880
    assert hx["country_stats"]["row_count"] == 240
    assert hx["waves"]["row_count"] >= 50
    assert hx["data_quality"]["row_count"] == 17
    assert hx["forecast_metrics"]["row_count"] == 15
