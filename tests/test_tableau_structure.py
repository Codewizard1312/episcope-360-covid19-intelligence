"""Tableau workbook XML structural & parser-error regression tests."""
from pathlib import Path
import lxml.etree as ET

TWB = Path("tableau/EpiScope_360_FINAL.twb")

def _root():
    return ET.parse(str(TWB)).getroot()

def test_xml_parses_cleanly():
    r = _root()
    assert r.tag == "workbook"
    assert r.get("version") == "18.1"

def test_no_computed_sort():
    assert len(_root().findall(".//computed-sort")) == 0

def test_no_hardcoded_local_paths():
    for el in _root().iter():
        for k, v in el.attrib.items():
            assert "C:/Users" not in (v or ""), f"Bad path in {el.tag}[@{k}]={v}"
            assert "C:\\Users" not in (v or ""), f"Bad path in {el.tag}[@{k}]={v}"
            assert "covid 19.jpeg" not in (v or "").lower()

def test_no_stale_usa_action_filter():
    for f in _root().findall(".//filter"):
        if "Action" in (f.get("column") or ""):
            for gf in f.findall("groupfilter"):
                assert "United States of America" not in (gf.get("member") or "")

def test_zero_safe_cfr_formula():
    calcs = _root().findall("./datasources/datasource/column[@name='[Reported_CFR]']/calculation")
    assert len(calcs) >= 1
    assert "IF SUM([New_cases]) > 0" in calcs[0].get("formula", "")

def test_deaths_format_not_forced_millions():
    nd = _root().find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[New_deaths]']")
    assert nd is not None
    assert "M" not in nd.get("default-format", "")

def test_geographic_roles():
    cc = _root().find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[Country_code]']")
    cn = _root().find("./datasources/datasource[@caption='WHO_Weekly']/column[@name='[Country]']")
    assert cc.get("semantic-role") == "[Country].[ISO3166_2]"
    assert cn.get("semantic-role") == "[Country].[Name]"

def test_dashboards_worksheets_and_windows():
    r = _root()
    ws = {w.get("name") for w in r.findall("./worksheets/worksheet")}
    db = {d.get("name") for d in r.findall("./dashboards/dashboard")}
    win = {w.get("name") for w in r.findall("./windows/window")}
    assert len(db) == 12
    assert len(ws) == 42
    assert (ws | db).issubset(win)


def test_zone_style_is_last_child_regression():
    r = _root()
    for z in r.findall(".//zone"):
        tags = [c.tag for c in z]
        if "zone-style" in tags:
            assert tags[-1] == "zone-style", f"zone-style not last child in zone id={z.get('id')}: {tags}"

def test_simple_id_on_worksheets_and_dashboards_regression():
    r = _root()
    for ws in r.findall("./worksheets/worksheet"):
        assert ws.find("simple-id") is not None, f"Missing simple-id on {ws.get('name')}"
    for db in r.findall("./dashboards/dashboard"):
        assert db.find("simple-id") is not None, f"Missing simple-id on {db.get('name')}"

def test_color_palette_nonempty_regression():
    r = _root()
    for cp in r.findall("./preferences/color-palette"):
        assert len(cp.findall("color")) >= 1, "Empty color-palette rejected by Tableau DTD"
