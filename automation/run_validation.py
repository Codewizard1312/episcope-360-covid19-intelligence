"""Comprehensive structural validator for EpiScope 360 Tableau workbook."""
from __future__ import annotations
import json, sys
from pathlib import Path
import lxml.etree as ET

def validate_twb(twb_path: str = "tableau/EpiScope_360_FINAL.twb") -> dict:
    p = Path(twb_path)
    issues = []
    checks = []

    def chk(name: str, ok: bool, detail: str):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            issues.append(f"{name}: {detail}")

    try:
        tree = ET.parse(str(p))
        root = tree.getroot()
        chk("xml_parses", True, f"Valid XML ({p.stat().st_size:,} bytes)")
    except Exception as e:
        chk("xml_parses", False, str(e))
        return {"passed": False, "checks": checks, "issues": issues}

    # Check unsupported computed-sort
    cs = root.findall(".//computed-sort")
    chk("no_computed_sort", len(cs) == 0, f"Found {len(cs)} <computed-sort> tags")

    # Check hardcoded local paths
    bad_paths = []
    for el in root.iter():
        for k, v in el.attrib.items():
            if v and ("C:/Users" in v or "C:\\Users" in v or "covid 19.jpeg" in v.lower()):
                bad_paths.append(f"{el.tag}[@{k}]={v}")
    chk("no_hardcoded_local_paths", len(bad_paths) == 0, f"Bad paths: {bad_paths}")

    # Check stale USA filter
    stale_usa = [f.get("column") for f in root.findall(".//filter") for gf in f.findall("groupfilter") if "United States of America" in (gf.get("member") or "") and "Action" in (f.get("column") or "")]
    chk("no_stale_usa_action_filter", len(stale_usa) == 0, f"Stale filters: {stale_usa}")

    # Check zero-safe CFR formula
    cfr_ok = False
    for c in root.findall("./datasources/datasource/column[@name='[Reported_CFR]']/calculation"):
        f = c.get("formula", "")
        if "IF SUM([New_cases]) > 0" in f and "SUM([New_deaths]) / SUM([New_cases])" in f:
            cfr_ok = True
    chk("zero_safe_cfr_formula", cfr_ok, "Reported_CFR guards against zero denominator")

    # Check geographic roles
    cc_sem = root.find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[Country_code]']")
    cn_sem = root.find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[Country]']")
    geo_ok = (cc_sem is not None and cc_sem.get("semantic-role") == "[Country].[ISO3166_2]"
              and cn_sem is not None and cn_sem.get("semantic-role") == "[Country].[Name]")
    chk("geographic_roles_correct", geo_ok, "Country_code=ISO3166_2, Country=Name")

    # Check New_deaths format not forced millions
    nd_col = root.find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[New_deaths]']")
    chk("deaths_format_clean", nd_col is not None and "M" not in nd_col.get("default-format", ""),
        f"New_deaths format={nd_col.get('default-format') if nd_col is not None else None}")

    # Check worksheets, dashboards, unique zone IDs, valid ws refs, windows
    ws_names = {w.get("name") for w in root.findall("./worksheets/worksheet")}
    db_els = root.findall("./dashboards/dashboard")
    db_names = {d.get("name") for d in db_els}
    chk("worksheet_count", len(ws_names) == 42, f"{len(ws_names)} worksheets")
    chk("dashboard_count", len(db_names) == 12, f"{len(db_names)} dashboards")

    # Check all 6 renamed original worksheets present
    orig_req = {"WS_01_Global_Cases_Deaths_Trend","WS_02_Top_Countries","WS_03_Global_Map",
                "WS_04_Total_Reported_Cases","WS_05_Total_Reported_Deaths","WS_06_Reported_Fatality_Ratio"}
    chk("original_6_ws_preserved", orig_req.issubset(ws_names), f"Missing: {orig_req - ws_names}")

    dup_zids = []
    bad_ws_refs = []
    for db in db_els:
        seen = set()
        for z in db.findall("./zones//zone"):
            zid = z.get("id")
            if zid in seen:
                dup_zids.append(f"{db.get('name')}:id={zid}")
            seen.add(zid)
            wn = z.get("name")
            if wn and wn not in ws_names:
                bad_ws_refs.append(f"{db.get('name')}:{wn}")
    chk("unique_zone_ids", len(dup_zids) == 0, f"Duplicates: {dup_zids}")
    chk("valid_ws_refs", len(bad_ws_refs) == 0, f"Invalid refs: {bad_ws_refs}")

    win_names = {w.get("name") for w in root.findall("./windows/window")}
    missing_wins = (ws_names | db_names) - win_names
    chk("all_windows_declared", len(missing_wins) == 0, f"Missing windows: {missing_wins}")

    # Check relative hyper paths resolve on disk
    missing_hyper = []
    for hc in root.findall(".//named-connection/connection[@class='hyper']"):
        dbn = hc.get("dbname", "")
        resolved = (p.parent / dbn).resolve()
        if not resolved.exists():
            missing_hyper.append(f"{dbn} -> {resolved}")
    chk("hyper_paths_resolve", len(missing_hyper) == 0, f"Missing: {missing_hyper}")

    # Check Phone layout on DB_01
    phone = root.find("./dashboards/dashboard[@name='DB_01_Executive_Command']/devicelayouts/devicelayout[@name='Phone']")
    chk("phone_layout_present", phone is not None, "DB_01 Phone layout preserved")

    res = {"workbook": str(p), "passed": len(issues) == 0, "total_checks": len(checks),
           "passed_count": sum(1 for c in checks if c["status"]=="PASS"),
           "failed_count": len(issues), "checks": checks, "issues": issues}
    Path("automation/structural_validation.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res

if __name__ == "__main__":
    r = validate_twb()
    print(f"STRUCTURAL VALIDATION: {r['passed_count']}/{r['total_checks']} PASS")
    for c in r["checks"]:
        print(f"  [{c['status']}] {c['check']}: {c['detail']}")
    sys.exit(0 if r["passed"] else 1)
