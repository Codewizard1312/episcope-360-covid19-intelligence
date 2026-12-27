"""Build tableau/EpiScope_360_FINAL.twb (12 Dashboards, 42 Worksheets, 7 Hyper Extracts)."""
from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from src.twb_schema import (
    CALCS_WEEKLY, COLS_COUNTRY, COLS_COV, COLS_DQ, COLS_FC, COLS_FCM, COLS_WAVES, COLS_WEEKLY,
    DS_COUNTRY, DS_COV, DS_DQ, DS_FC, DS_FCM, DS_WAVES, DS_WEEKLY, NAV_TARGETS, PARAMS,
)
from src.twb_worksheets import build_all_worksheets
from src.twb_xml_helpers import PALETTE, add_hyper_datasource, add_parameters_datasource, build_dashboard, sub

def build_workbook(out_path: str = "tableau/EpiScope_360_FINAL.twb", hyper_prefix: str = "../data/processed") -> Path:
    root = ET.Element("workbook", {
        "original-version": "18.1",
        "source-build": "2024.2.2 (20242.24.0807.0327)",
        "source-platform": "win",
        "version": "18.1",
    })
    manifest = sub(root, "document-format-change-manifest")
    for tag in ["AutoCreateAndUpdateDSDPhoneLayouts", "IntuitiveSorting", "IntuitiveSorting_SP2",
                "MapboxVectorStylesAndLayers", "SetMembershipControl", "SheetIdentifierTracking",
                "WindowsPersistSimpleIdentifiers"]:
        sub(manifest, tag)

    prefs = sub(root, "preferences")
    cp = sub(prefs, "color-palette", {"name": "Midnight Teal", "type": "regular"})
    for hx in [PALETTE["accent_teal"], PALETTE["accent_cyan"], PALETTE["deaths_rose"],
               PALETTE["warning_amber"], PALETTE["pass_green"], "#818cf8", "#f472b6", "#64748b"]:
        sub(cp, "color", text=hx)

    dss = sub(root, "datasources")
    add_parameters_datasource(dss, PARAMS)
    add_hyper_datasource(dss, DS_WEEKLY, "WHO_Weekly", f"{hyper_prefix}/episcope360_who_weekly.hyper", COLS_WEEKLY, CALCS_WEEKLY)
    add_hyper_datasource(dss, DS_COUNTRY, "Country_Stats", f"{hyper_prefix}/episcope360_country_stats.hyper", COLS_COUNTRY)
    add_hyper_datasource(dss, DS_WAVES, "Wave_Events", f"{hyper_prefix}/episcope360_waves.hyper", COLS_WAVES)
    add_hyper_datasource(dss, DS_FC, "Forecasts", f"{hyper_prefix}/episcope360_forecasts.hyper", COLS_FC)
    add_hyper_datasource(dss, DS_FCM, "Forecast_Metrics", f"{hyper_prefix}/episcope360_forecast_metrics.hyper", COLS_FCM)
    add_hyper_datasource(dss, DS_DQ, "Data_Quality", f"{hyper_prefix}/episcope360_data_quality.hyper", COLS_DQ)
    add_hyper_datasource(dss, DS_COV, "Reporting_Coverage", f"{hyper_prefix}/episcope360_reporting_coverage.hyper", COLS_COV)

    actions = sub(root, "actions")
    a1 = sub(actions, "action", {"caption": "Filter Dashboard by Selected Country", "name": "[Action_Country_Filter]"})
    sub(a1, "activation", {"auto-clear": "true", "type": "on-select"})
    sub(a1, "source", {"dashboard": "DB_01_Executive_Command", "type": "sheet", "worksheet": "WS_02_Top_Countries"})
    cmd = sub(a1, "command", {"command": "tsc:tsl-filter"})
    sub(cmd, "param", {"name": "special-fields", "value": "all"})
    sub(cmd, "param", {"name": "target", "value": "DB_01_Executive_Command"})

    wss = sub(root, "worksheets")
    w_names = build_all_worksheets(wss)

    dbs = sub(root, "dashboards")
    ftr = "Source: World Health Organization (CC BY 4.0, 2020-01-05 to 2026-12-06 weekly, 86,880 rows) & World Bank SP.POP.TOTL (CC BY 4.0). Historical surveillance analytics - not clinical/diagnostic data."
    db_names = []
    def add_db(name, title, subtitle, zones, phone=False):
        build_dashboard(dbs, name, title, subtitle, zones, NAV_TARGETS, ftr, add_phone_layout=phone)
        db_names.append(name)

    add_db("DB_01_Executive_Command", "GLOBAL EXECUTIVE COMMAND CENTRE", "WHO Weekly Snapshot: 2020-01-05 to 2026-12-06", [
        {"ws_name":"WS_04_Total_Reported_Cases","x":500,"y":12000,"w":24000,"h":13000,"border":PALETTE["accent_teal"]},
        {"ws_name":"WS_05_Total_Reported_Deaths","x":25500,"y":12000,"w":24000,"h":13000,"border":PALETTE["deaths_rose"]},
        {"ws_name":"WS_06_Reported_Fatality_Ratio","x":50500,"y":12000,"w":24000,"h":13000,"border":PALETTE["warning_amber"]},
        {"ws_name":"WS_07_Reporting_Entities","x":75500,"y":12000,"w":24000,"h":13000,"border":PALETTE["accent_cyan"]},
        {"ws_name":"WS_03_Global_Map","x":500,"y":26000,"w":55000,"h":41000},
        {"ws_name":"WS_02_Top_Countries","x":56500,"y":26000,"w":43000,"h":41000},
        {"ws_name":"WS_01_Global_Cases_Deaths_Trend","x":500,"y":68000,"w":77000,"h":27000},
        {"type":"text","x":78500,"y":68000,"w":21000,"h":27000,"title":"KEY NOTES","fontsize":"8",
         "text":"* Click a country in Top 15 to cross-filter.\n* Original 2020-2022 daily Hyper preserved.\n* Refreshed WHO weekly data runs to 2026-12-06."},
    ], phone=True)
    add_db("DB_02_Transmission_Intel", "GLOBAL TRANSMISSION INTELLIGENCE", "Weekly, Monthly, Annual & Heatmap Analysis", [
        {"ws_name":"WS_08_Weekly_Cases_Full","x":500,"y":12000,"w":63000,"h":41000},
        {"ws_name":"WS_10_Annual_Cases_YoY","x":64500,"y":12000,"w":35000,"h":41000},
        {"ws_name":"WS_09_Monthly_Cases_Bars","x":500,"y":54000,"w":53000,"h":41000},
        {"ws_name":"WS_11_Calendar_Heatmap","x":54500,"y":54000,"w":45000,"h":41000},
    ])
    add_db("DB_03_Mortality_Severity", "MORTALITY & CASE-FATALITY ANALYSIS", "Zero-Safe Reported CFR - Not Infection Fatality Rate", [
        {"ws_name":"WS_12_Weekly_Deaths_Trend","x":500,"y":12000,"w":50000,"h":40000},
        {"ws_name":"WS_13_CFR_Over_Time","x":51500,"y":12000,"w":48000,"h":40000},
        {"ws_name":"WS_14_Top_Deaths_Countries","x":500,"y":53000,"w":48000,"h":42000},
        {"ws_name":"WS_15_Cases_vs_Deaths_Scatter","x":49500,"y":53000,"w":50000,"h":42000},
    ])
    add_db("DB_04_WHO_Regional_Intel", "WHO REGIONAL INTELLIGENCE", "EURO | WPRO | AMRO | SEARO | EMRO | AFRO", [
        {"ws_name":"WS_16_Regional_Cases_Bar","x":500,"y":12000,"w":49000,"h":38000},
        {"ws_name":"WS_17_Regional_Deaths_Bar","x":50500,"y":12000,"w":49000,"h":38000},
        {"ws_name":"WS_18_Regional_Trend_Lines","x":500,"y":51000,"w":54000,"h":44000},
        {"ws_name":"WS_19_Regional_Annual_Mix","x":55500,"y":51000,"w":44000,"h":44000},
    ])
    add_db("DB_05_Country_Benchmarking", "COUNTRY BENCHMARKING & NORMALIZATION", "Peers & World Bank Per-100k Rates (n=214 Matched)", [
        {"ws_name":"WS_20_Peer_Cases_Trend","x":500,"y":12000,"w":60000,"h":40000},
        {"ws_name":"WS_23_Global_Share_Bar","x":61500,"y":12000,"w":38000,"h":40000},
        {"ws_name":"WS_21_Cases_Per_100k_Bar","x":500,"y":53000,"w":49000,"h":42000},
        {"ws_name":"WS_22_Deaths_Per_100k_Bar","x":50500,"y":53000,"w":49000,"h":42000},
    ])
    add_db("DB_06_India_Intelligence", "INDIA COVID-19 INTELLIGENCE", "National WHO Reporting (IN / SEARO) - No State Fabrication", [
        {"ws_name":"WS_24_India_KPI_Cases","x":500,"y":12000,"w":26000,"h":14000,"border":PALETTE["accent_teal"]},
        {"ws_name":"WS_25_India_KPI_Deaths","x":27500,"y":12000,"w":26000,"h":14000,"border":PALETTE["deaths_rose"]},
        {"ws_name":"WS_26_India_KPI_CFR","x":54500,"y":12000,"w":24000,"h":14000,"border":PALETTE["warning_amber"]},
        {"type":"text","x":79500,"y":12000,"w":20000,"h":14000,"title":"INDIA CONTEXT","fontsize":"8","text":"Peak: 2021-05-09 (2.74M/wk)\nDeath peak: 2021-05-23 (28,982)\nPop: 1.46B (WB 2025)"},
        {"ws_name":"WS_27_India_Cases_Trend","x":500,"y":27000,"w":49000,"h":36000},
        {"ws_name":"WS_28_India_Deaths_Trend","x":50500,"y":27000,"w":49000,"h":36000},
        {"ws_name":"WS_29_India_vs_SEARO_Annual","x":500,"y":64000,"w":99000,"h":31000},
    ])
    add_db("DB_07_Pandemic_Waves", "PANDEMIC WAVE DETECTION", "Algorithmic Peaks (scipy.signal.find_peaks, 4w Smooth)", [
        {"ws_name":"WS_30_Global_Waves_Cases","x":500,"y":12000,"w":48000,"h":40000},
        {"ws_name":"WS_32_Wave_Peak_By_Country","x":49500,"y":12000,"w":50000,"h":40000},
        {"ws_name":"WS_31_Wave_Duration_Gantt","x":500,"y":53000,"w":99000,"h":42000},
    ])
    add_db("DB_08_Geographic_Risk", "GEOGRAPHIC RISK INTELLIGENCE", "Population-Normalized Global Choropleth Maps", [
        {"ws_name":"WS_33_Map_Cases_100k","x":500,"y":12000,"w":49000,"h":72000},
        {"ws_name":"WS_34_Map_Deaths_100k","x":50500,"y":12000,"w":49000,"h":72000},
        {"type":"text","x":500,"y":85000,"w":99000,"h":10000,"title":"GEOGRAPHIC NOTE","fontsize":"8","text":"Rates normalized by World Bank SP.POP.TOTL (214 matched countries). Unmatched territories & 6 XX* conveyances kept NULL. Historical burden != current risk."},
    ])
    add_db("DB_09_Statistical_Anomalies", "STATISTICAL & ANOMALY ANALYSIS", "IQR Outliers, Robust Z-Scores & Retrospective Adjustments", [
        {"ws_name":"WS_35_CFR_Outlier_Distribution","x":500,"y":12000,"w":58000,"h":68000},
        {"ws_name":"WS_36_Negative_Adjustments_Year","x":59500,"y":12000,"w":40000,"h":68000},
        {"type":"text","x":500,"y":81000,"w":99000,"h":14000,"title":"METHODOLOGY","fontsize":"8","text":"Negative weekly adjustments (18 case, 13 death rows) preserved without clipping. IQR/MAD outlier detection applies >=10,000 cumulative case threshold. Correlation != causation."},
    ])
    add_db("DB_10_Historical_Forecasting", "EPIDEMIOLOGICAL FORECASTING", "Chronological 26w Holdout + 3-Fold Rolling CV (No Leakage)", [
        {"ws_name":"WS_37_Forecast_Global_Cases","x":500,"y":12000,"w":63000,"h":68000},
        {"ws_name":"WS_38_Forecast_Model_MAE","x":64500,"y":12000,"w":35000,"h":68000},
        {"type":"text","x":500,"y":81000,"w":99000,"h":14000,"title":"FORECAST DISCLOSURE","fontsize":"8","text":"Cutoff: 2026-06-07 | Holdout: 26w. Best Global Cases: ARIMA(2,1,2) MAE=9,986 (WAPE 46.4%). Best Global Deaths: MA(4w) MAE=95.1. India Weekly Cases: all-zero/null in test window."},
    ])
    add_db("DB_11_Trend_Decline", "PANDEMIC TREND DECLINE ANALYSIS", "Reported Transmission Decline vs Peak - NOT Patient Recovery", [
        {"ws_name":"WS_39_Decline_From_Peak","x":500,"y":12000,"w":99000,"h":68000},
        {"type":"text","x":500,"y":81000,"w":99000,"h":14000,"title":"EPIDEMIOLOGICAL DISTINCTION","fontsize":"8","text":"WHO global data does NOT include patient recovery counts. Shows % change from each country's historical 4-week rolling peak."},
    ])
    add_db("DB_12_Data_Quality_Gov", "DATA QUALITY & GOVERNANCE", "Programmatic Checks (12 PASS | 5 WARN | 0 FAIL)", [
        {"ws_name":"WS_40_DQ_Status_Counts","x":500,"y":12000,"w":32000,"h":34000},
        {"ws_name":"WS_42_Reporting_Completeness","x":33500,"y":12000,"w":66000,"h":34000},
        {"ws_name":"WS_41_DQ_Matrix","x":500,"y":47000,"w":99000,"h":48000},
    ])

    wins = sub(root, "windows")
    for wn in w_names:
        w_el = sub(wins, "window", {"class": "worksheet", "name": wn})
        sub(w_el, "cards")
        sub(w_el, "viewpoint")
        sub(w_el, "simple-id", {"uuid": "{" + str(uuid.uuid4()).upper() + "}"})
    for dn in db_names:
        attr = {"class": "dashboard", "name": dn}
        if dn == "DB_01_Executive_Command":
            attr["maximized"] = "true"
        w_el = sub(wins, "window", attr)
        vps = sub(w_el, "viewpoints")
        db_el = dbs.find(f"dashboard[@name='{dn}']")
        seen_ws = set()
        if db_el is not None:
            for z in db_el.findall("./zones//zone"):
                wn = z.get("name")
                if wn and wn not in seen_ws:
                    seen_ws.add(wn)
                    vp = sub(vps, "viewpoint", {"name": wn})
                    sub(vp, "zoom", {"type": "entire-view"})
        sub(w_el, "active", {"id": "-1"})
        sub(w_el, "simple-id", {"uuid": "{" + str(uuid.uuid4()).upper() + "}"})

    ET.indent(root, space="  ")
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b"<?xml version='1.0' encoding='utf-8' ?>\n" + ET.tostring(root, encoding="utf-8"))
    print(f"Generated {out} ({out.stat().st_size:,} bytes) | {len(db_names)} dashboards | {len(w_names)} worksheets")
    return out

if __name__ == "__main__":
    build_workbook()
