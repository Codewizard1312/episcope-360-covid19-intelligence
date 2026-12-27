"""42 worksheet definitions for EpiScope 360 (incl. 6 upgraded original worksheets)."""
from __future__ import annotations
from src.twb_schema import (
    CALCS_WEEKLY, COLS_COUNTRY, COLS_COV, COLS_DQ, COLS_FC, COLS_FCM, COLS_WAVES, COLS_WEEKLY,
    DS_COUNTRY, DS_COV, DS_DQ, DS_FC, DS_FCM, DS_WAVES, DS_WEEKLY,
)
from src.twb_xml_helpers import PALETTE, build_worksheet

def _cr(lst, name): return next(c for c in lst if c["name"] == name)

def build_all_worksheets(wss) -> list[str]:
    w_names = []
    def add_ws(**kw):
        build_worksheet(wss, **kw)
        w_names.append(kw["name"])
    cw = lambda n: _cr(COLS_WEEKLY, n)
    cc = lambda n: _cr(COLS_COUNTRY, n)
    cv = lambda n: _cr(COLS_WAVES, n)
    cf = lambda n: _cr(COLS_FC, n)
    cm = lambda n: _cr(COLS_FCM, n)
    cdq = lambda n: _cr(COLS_DQ, n)
    ccov = lambda n: _cr(COLS_COV, n)
    calc = lambda n: _cr(CALCS_WEEKLY, n)
    inst = lambda col, der, name, typ="nominal": {"column": col, "derivation": der, "name": name, "type": typ}

    # DB 01: Executive Command (6 upgraded original worksheets + 1 entity KPI)
    add_ws(name="WS_04_Total_Reported_Cases", title="TOTAL REPORTED CASES", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("New_cases")], instances=[inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[sum:New_cases:qk]")],
           is_kpi=True, label_text=f"[{DS_WEEKLY}].[sum:New_cases:qk]", label_color=PALETTE["accent_teal"], label_size="19", subtitle_kpi="Global incident sum (2020-2026)")
    add_ws(name="WS_05_Total_Reported_Deaths", title="TOTAL REPORTED DEATHS", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("New_deaths")], instances=[inst("New_deaths","Sum","sum:New_deaths:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[sum:New_deaths:qk]")],
           is_kpi=True, label_text=f"[{DS_WEEKLY}].[sum:New_deaths:qk]", label_color=PALETTE["deaths_rose"], label_size="19", subtitle_kpi="WHO reported deaths")
    add_ws(name="WS_06_Reported_Fatality_Ratio", title="REPORTED CASE-FATALITY RATIO", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("New_cases"),cw("New_deaths"),calc("Reported_CFR")], instances=[inst("Reported_CFR","User","usr:Reported_CFR:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[usr:Reported_CFR:qk]")],
           is_kpi=True, label_text=f"[{DS_WEEKLY}].[usr:Reported_CFR:qk]", label_color=PALETTE["warning_amber"], label_size="19", subtitle_kpi="Zero-safe ratio (not IFR)")
    add_ws(name="WS_07_Reporting_Entities", title="COUNTRIES & TERRITORIES", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country"),cw("is_conveyance"),calc("Reporting_Entities")], instances=[inst("Reporting_Entities","User","usr:Reporting_Entities:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[usr:Reporting_Entities:qk]")],
           is_kpi=True, label_text=f"[{DS_WEEKLY}].[usr:Reporting_Entities:qk]", label_color=PALETTE["accent_cyan"], label_size="19", subtitle_kpi="Excl. 6 XX* conveyances")
    add_ws(name="WS_01_Global_Cases_Deaths_Trend", title="Monthly Reported Cases Trend (WHO Global, 2020-2026)", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("New_cases")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Area", mark_color=PALETTE["accent_teal"])
    add_ws(name="WS_02_Top_Countries", title="Top 15 Countries by Reported Cases", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country"),cw("New_cases"),cw("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", rows_expr=f"[{DS_WEEKLY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["accent_cyan"],
           filters=[{"column":f"[{DS_WEEKLY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},
                    {"column":f"[{DS_WEEKLY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":15,"top_n_expr":"SUM([New_cases])"}],
           sorts=[{"dimension":f"[{DS_WEEKLY}].[none:Country:nk]","measure":f"[{DS_WEEKLY}].[sum:New_cases:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_03_Global_Map", title="Global Cumulative Reported Cases Map (ISO-2)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country_code"),cc("Latest_Cumulative_Cases")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Latest_Cumulative_Cases","Sum","sum:Latest_Cumulative_Cases:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[Longitude (generated)]", rows_expr=f"[{DS_COUNTRY}].[Latitude (generated)]", mark_class="Multipolygon", is_map=True,
           encodings=[("color", f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Cases:qk]"),("lod", f"[{DS_COUNTRY}].[none:Country_code:nk]")], mark_color=PALETTE["accent_teal"])

    # DB 02: Transmission
    add_ws(name="WS_08_Weekly_Cases_Full", title="Global Weekly Reported Cases (Weekly Cadence)", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("New_cases")], instances=[inst("Date_reported","Week-Trunc","twk:Date_reported:qk","quantitative"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[twk:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Line", mark_color=PALETTE["accent_teal"])
    add_ws(name="WS_09_Monthly_Cases_Bars", title="Monthly Reported Cases (2020-2026)", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("New_cases")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Bar", mark_color=PALETTE["accent_cyan"])
    add_ws(name="WS_10_Annual_Cases_YoY", title="Annual Global Reported Cases by Year", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Year"),cw("New_cases")], instances=[inst("Year","None","none:Year:ok","ordinal"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[none:Year:ok]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Bar", mark_color=PALETTE["accent_teal"], show_labels=True)
    add_ws(name="WS_11_Calendar_Heatmap", title="Transmission Heatmap: Year x Month", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Year"),cw("Month"),cw("New_cases")], instances=[inst("Year","None","none:Year:ok","ordinal"),inst("Month","None","none:Month:ok","ordinal"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[none:Month:ok]", rows_expr=f"[{DS_WEEKLY}].[none:Year:ok]", mark_class="Square", encodings=[("color", f"[{DS_WEEKLY}].[sum:New_cases:qk]")])

    # DB 03: Mortality & Severity
    add_ws(name="WS_12_Weekly_Deaths_Trend", title="Global Monthly Reported Deaths Trend", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("New_deaths")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("New_deaths","Sum","sum:New_deaths:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_deaths:qk]", mark_class="Area", mark_color=PALETTE["deaths_rose"])
    add_ws(name="WS_13_CFR_Over_Time", title="Reported Case-Fatality Ratio Over Time", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("New_cases"),cw("New_deaths"),calc("Reported_CFR")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("Reported_CFR","User","usr:Reported_CFR:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[usr:Reported_CFR:qk]", mark_class="Line", mark_color=PALETTE["warning_amber"])
    add_ws(name="WS_14_Top_Deaths_Countries", title="Top 15 Countries by Reported Deaths", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("Latest_Cumulative_Deaths"),cc("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("Latest_Cumulative_Deaths","Sum","sum:Latest_Cumulative_Deaths:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Deaths:qk]", rows_expr=f"[{DS_COUNTRY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["deaths_rose"],
           filters=[{"column":f"[{DS_COUNTRY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},{"column":f"[{DS_COUNTRY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":15,"top_n_expr":"SUM([Latest_Cumulative_Deaths])"}],
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:Country:nk]","measure":f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Deaths:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_15_Cases_vs_Deaths_Scatter", title="Cases vs Deaths by Country (WHO Region)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("WHO_region_clean"),cc("Latest_Cumulative_Cases"),cc("Latest_Cumulative_Deaths")],
           instances=[inst("Country","None","none:Country:nk"),inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("Latest_Cumulative_Cases","Sum","sum:Latest_Cumulative_Cases:qk","quantitative"),inst("Latest_Cumulative_Deaths","Sum","sum:Latest_Cumulative_Deaths:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Cases:qk]", rows_expr=f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Deaths:qk]", mark_class="Circle",
           encodings=[("color", f"[{DS_COUNTRY}].[none:WHO_region_clean:nk]"),("lod", f"[{DS_COUNTRY}].[none:Country:nk]")])

    # DB 04: WHO Regional Intel
    add_ws(name="WS_16_Regional_Cases_Bar", title="Total Reported Cases by WHO Region", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("WHO_region_clean"),cc("Latest_Cumulative_Cases")], instances=[inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("Latest_Cumulative_Cases","Sum","sum:Latest_Cumulative_Cases:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Cases:qk]", rows_expr=f"[{DS_COUNTRY}].[none:WHO_region_clean:nk]", mark_class="Bar", mark_color=PALETTE["accent_teal"], show_labels=True,
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:WHO_region_clean:nk]","measure":f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Cases:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_17_Regional_Deaths_Bar", title="Total Reported Deaths by WHO Region", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("WHO_region_clean"),cc("Latest_Cumulative_Deaths")], instances=[inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("Latest_Cumulative_Deaths","Sum","sum:Latest_Cumulative_Deaths:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Deaths:qk]", rows_expr=f"[{DS_COUNTRY}].[none:WHO_region_clean:nk]", mark_class="Bar", mark_color=PALETTE["deaths_rose"], show_labels=True,
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:WHO_region_clean:nk]","measure":f"[{DS_COUNTRY}].[sum:Latest_Cumulative_Deaths:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_18_Regional_Trend_Lines", title="Regional Monthly Case Trends", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("WHO_region_clean"),cw("New_cases")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Line", encodings=[("color", f"[{DS_WEEKLY}].[none:WHO_region_clean:nk]")])
    add_ws(name="WS_19_Regional_Annual_Mix", title="Annual WHO Regional Case Contribution", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Year"),cw("WHO_region_clean"),cw("New_cases")], instances=[inst("Year","None","none:Year:ok","ordinal"),inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[none:Year:ok]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Bar", encodings=[("color", f"[{DS_WEEKLY}].[none:WHO_region_clean:nk]")])

    # DB 05: Country Benchmarking
    add_ws(name="WS_20_Peer_Cases_Trend", title="Peer Countries Monthly Cases (IN, US, BR, FR, DE, GB)", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Date_reported"),cw("Country"),cw("New_cases")], instances=[inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("Country","None","none:Country:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Line", encodings=[("color", f"[{DS_WEEKLY}].[none:Country:nk]")],
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country:nk]","level":"[none:Country:nk]","members":['"India"','"United States of America"','"Brazil"','"France"','"Germany"','"United Kingdom of Great Britain and Northern Ireland"']}])
    add_ws(name="WS_21_Cases_Per_100k_Bar", title="Top 15: Cases per 100k (World Bank)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("Cases_per_100k"),cc("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("Cases_per_100k","Sum","sum:Cases_per_100k:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Cases_per_100k:qk]", rows_expr=f"[{DS_COUNTRY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["accent_cyan"],
           filters=[{"column":f"[{DS_COUNTRY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},{"column":f"[{DS_COUNTRY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":15,"top_n_expr":"SUM([Cases_per_100k])"}],
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:Country:nk]","measure":f"[{DS_COUNTRY}].[sum:Cases_per_100k:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_22_Deaths_Per_100k_Bar", title="Top 15: Deaths per 100k (World Bank)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("Deaths_per_100k"),cc("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("Deaths_per_100k","Sum","sum:Deaths_per_100k:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Deaths_per_100k:qk]", rows_expr=f"[{DS_COUNTRY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["deaths_rose"],
           filters=[{"column":f"[{DS_COUNTRY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},{"column":f"[{DS_COUNTRY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":15,"top_n_expr":"SUM([Deaths_per_100k])"}],
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:Country:nk]","measure":f"[{DS_COUNTRY}].[sum:Deaths_per_100k:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_23_Global_Share_Bar", title="Global Case Share % (Top 10)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("Global_Case_Share_Pct"),cc("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("Global_Case_Share_Pct","Sum","sum:Global_Case_Share_Pct:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Global_Case_Share_Pct:qk]", rows_expr=f"[{DS_COUNTRY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["accent_teal"], show_labels=True,
           filters=[{"column":f"[{DS_COUNTRY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},{"column":f"[{DS_COUNTRY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":10,"top_n_expr":"SUM([Global_Case_Share_Pct])"}],
           sorts=[{"dimension":f"[{DS_COUNTRY}].[none:Country:nk]","measure":f"[{DS_COUNTRY}].[sum:Global_Case_Share_Pct:qk]","shelf":"rows","direction":"DESC"}])

    # DB 06: India Intelligence
    add_ws(name="WS_24_India_KPI_Cases", title="INDIA REPORTED CASES", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country_code"),cw("New_cases")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[sum:New_cases:qk]")], is_kpi=True, label_text=f"[{DS_WEEKLY}].[sum:New_cases:qk]", label_color=PALETTE["accent_teal"], label_size="19", subtitle_kpi="72.5% SEARO | 5.8% Global",
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country_code:nk]","level":"[none:Country_code:nk]","member":'"IN"'}])
    add_ws(name="WS_25_India_KPI_Deaths", title="INDIA REPORTED DEATHS", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country_code"),cw("New_deaths")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("New_deaths","Sum","sum:New_deaths:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[sum:New_deaths:qk]")], is_kpi=True, label_text=f"[{DS_WEEKLY}].[sum:New_deaths:qk]", label_color=PALETTE["deaths_rose"], label_size="19", subtitle_kpi="66.0% SEARO | 7.5% Global",
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country_code:nk]","level":"[none:Country_code:nk]","member":'"IN"'}])
    add_ws(name="WS_26_India_KPI_CFR", title="INDIA REPORTED CFR", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country_code"),cw("New_cases"),cw("New_deaths"),calc("Reported_CFR")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Reported_CFR","User","usr:Reported_CFR:qk","quantitative")],
           mark_class="Text", encodings=[("text", f"[{DS_WEEKLY}].[usr:Reported_CFR:qk]")], is_kpi=True, label_text=f"[{DS_WEEKLY}].[usr:Reported_CFR:qk]", label_color=PALETTE["warning_amber"], label_size="19", subtitle_kpi="Zero-safe ratio",
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country_code:nk]","level":"[none:Country_code:nk]","member":'"IN"'}])
    add_ws(name="WS_27_India_Cases_Trend", title="India Monthly Reported Cases (Peak: May 2021)", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country_code"),cw("Date_reported"),cw("New_cases")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Area", mark_color=PALETTE["accent_teal"],
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country_code:nk]","level":"[none:Country_code:nk]","member":'"IN"'}])
    add_ws(name="WS_28_India_Deaths_Trend", title="India Monthly Reported Deaths", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("Country_code"),cw("Date_reported"),cw("New_deaths")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Date_reported","Month-Trunc","tmn:Date_reported:qk","quantitative"),inst("New_deaths","Sum","sum:New_deaths:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[tmn:Date_reported:qk]", rows_expr=f"[{DS_WEEKLY}].[sum:New_deaths:qk]", mark_class="Area", mark_color=PALETTE["deaths_rose"],
           filters=[{"column":f"[{DS_WEEKLY}].[none:Country_code:nk]","level":"[none:Country_code:nk]","member":'"IN"'}])
    add_ws(name="WS_29_India_vs_SEARO_Annual", title="India vs SEARO (excl. India) Annual Cases", ds_id=DS_WEEKLY, ds_caption="WHO_Weekly",
           col_defs=[cw("WHO_region_clean"),cw("Country_code"),cw("Year"),cw("New_cases"),calc("India_Comparison_Group")],
           instances=[inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("Year","None","none:Year:ok","ordinal"),inst("India_Comparison_Group","None","none:India_Comparison_Group:nk"),inst("New_cases","Sum","sum:New_cases:qk","quantitative")],
           cols_expr=f"[{DS_WEEKLY}].[none:Year:ok]", rows_expr=f"[{DS_WEEKLY}].[sum:New_cases:qk]", mark_class="Bar", encodings=[("color", f"[{DS_WEEKLY}].[none:India_Comparison_Group:nk]")],
           filters=[{"column":f"[{DS_WEEKLY}].[none:WHO_region_clean:nk]","level":"[none:WHO_region_clean:nk]","member":'"SEARO"'}])

    # DB 07-12
    add_ws(name="WS_30_Global_Waves_Cases", title="Global Algorithmic Pandemic Waves (Total Cases)", ds_id=DS_WAVES, ds_caption="Wave_Events",
           col_defs=[cv("Scope_Type"),cv("Wave_Label"),cv("Wave_Total_Cases")], instances=[inst("Scope_Type","None","none:Scope_Type:nk"),inst("Wave_Label","None","none:Wave_Label:nk"),inst("Wave_Total_Cases","Sum","sum:Wave_Total_Cases:qk","quantitative")],
           cols_expr=f"[{DS_WAVES}].[none:Wave_Label:nk]", rows_expr=f"[{DS_WAVES}].[sum:Wave_Total_Cases:qk]", mark_class="Bar", mark_color=PALETTE["accent_teal"], show_labels=True,
           filters=[{"column":f"[{DS_WAVES}].[none:Scope_Type:nk]","level":"[none:Scope_Type:nk]","member":'"Global"'}])
    add_ws(name="WS_31_Wave_Duration_Gantt", title="Detected Wave Timeline & Duration (Weeks)", ds_id=DS_WAVES, ds_caption="Wave_Events",
           col_defs=[cv("Scope_Type"),cv("Scope_Name"),cv("Start_Date"),cv("Duration_Weeks")], instances=[inst("Scope_Type","None","none:Scope_Type:nk"),inst("Scope_Name","None","none:Scope_Name:nk"),inst("Start_Date","None","none:Start_Date:qk","quantitative"),inst("Duration_Weeks","Sum","sum:Duration_Weeks:qk","quantitative")],
           cols_expr=f"[{DS_WAVES}].[none:Start_Date:qk]", rows_expr=f"[{DS_WAVES}].[none:Scope_Name:nk]", mark_class="GanttBar", encodings=[("size", f"[{DS_WAVES}].[sum:Duration_Weeks:qk]"),("color", f"[{DS_WAVES}].[none:Scope_Type:nk]")])
    add_ws(name="WS_32_Wave_Peak_By_Country", title="Peak Weekly Cases Across Country Waves", ds_id=DS_WAVES, ds_caption="Wave_Events",
           col_defs=[cv("Scope_Type"),cv("Scope_Name"),cv("Peak_Weekly_Cases_Raw")], instances=[inst("Scope_Type","None","none:Scope_Type:nk"),inst("Scope_Name","None","none:Scope_Name:nk"),inst("Peak_Weekly_Cases_Raw","Max","max:Peak_Weekly_Cases_Raw:qk","quantitative")],
           cols_expr=f"[{DS_WAVES}].[max:Peak_Weekly_Cases_Raw:qk]", rows_expr=f"[{DS_WAVES}].[none:Scope_Name:nk]", mark_class="Bar", mark_color=PALETTE["accent_cyan"],
           filters=[{"column":f"[{DS_WAVES}].[none:Scope_Type:nk]","level":"[none:Scope_Type:nk]","member":'"Country"'}],
           sorts=[{"dimension":f"[{DS_WAVES}].[none:Scope_Name:nk]","measure":f"[{DS_WAVES}].[max:Peak_Weekly_Cases_Raw:qk]","shelf":"rows","direction":"DESC"}])
    add_ws(name="WS_33_Map_Cases_100k", title="Global Cases per 100,000 Population", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country_code"),cc("Cases_per_100k")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Cases_per_100k","Sum","sum:Cases_per_100k:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[Longitude (generated)]", rows_expr=f"[{DS_COUNTRY}].[Latitude (generated)]", mark_class="Multipolygon", is_map=True, encodings=[("color", f"[{DS_COUNTRY}].[sum:Cases_per_100k:qk]"),("lod", f"[{DS_COUNTRY}].[none:Country_code:nk]")])
    add_ws(name="WS_34_Map_Deaths_100k", title="Global Deaths per 100,000 Population", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country_code"),cc("Deaths_per_100k")], instances=[inst("Country_code","None","none:Country_code:nk"),inst("Deaths_per_100k","Sum","sum:Deaths_per_100k:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[Longitude (generated)]", rows_expr=f"[{DS_COUNTRY}].[Latitude (generated)]", mark_class="Multipolygon", is_map=True, encodings=[("color", f"[{DS_COUNTRY}].[sum:Deaths_per_100k:qk]"),("lod", f"[{DS_COUNTRY}].[none:Country_code:nk]")])
    add_ws(name="WS_35_CFR_Outlier_Distribution", title="Reported CFR IQR Outliers (>=10k Cases)", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("CFR_Pct"),cc("CFR_Outlier_Flag")], instances=[inst("Country","None","none:Country:nk"),inst("CFR_Outlier_Flag","None","none:CFR_Outlier_Flag:nk"),inst("CFR_Pct","Sum","sum:CFR_Pct:qk","quantitative")],
           cols_expr=f"[{DS_COUNTRY}].[sum:CFR_Pct:qk]", rows_expr=f"[{DS_COUNTRY}].[none:CFR_Outlier_Flag:nk]", mark_class="Circle", encodings=[("color", f"[{DS_COUNTRY}].[none:CFR_Outlier_Flag:nk]"),("lod", f"[{DS_COUNTRY}].[none:Country:nk]")])
    add_ws(name="WS_36_Negative_Adjustments_Year", title="Negative Case Adjustments by Year (Preserved)", ds_id=DS_COV, ds_caption="Reporting_Coverage",
           col_defs=[ccov("Year"),ccov("Negative_Case_Adj")], instances=[inst("Year","None","none:Year:ok","ordinal"),inst("Negative_Case_Adj","Sum","sum:Negative_Case_Adj:qk","quantitative")],
           cols_expr=f"[{DS_COV}].[none:Year:ok]", rows_expr=f"[{DS_COV}].[sum:Negative_Case_Adj:qk]", mark_class="Bar", mark_color=PALETTE["warning_amber"], show_labels=True)
    add_ws(name="WS_37_Forecast_Global_Cases", title="Global Weekly Cases - Backtest & 8w Horizon", ds_id=DS_FC, ds_caption="Forecasts",
           col_defs=[cf("Target"),cf("Date"),cf("Model"),cf("Value")], instances=[inst("Target","None","none:Target:nk"),inst("Date","None","none:Date:qk","quantitative"),inst("Model","None","none:Model:nk"),inst("Value","Sum","sum:Value:qk","quantitative")],
           cols_expr=f"[{DS_FC}].[none:Date:qk]", rows_expr=f"[{DS_FC}].[sum:Value:qk]", mark_class="Line", encodings=[("color", f"[{DS_FC}].[none:Model:nk]")],
           filters=[{"column":f"[{DS_FC}].[none:Target:nk]","level":"[none:Target:nk]","member":'"Global Weekly Cases"'}])
    add_ws(name="WS_38_Forecast_Model_MAE", title="Model Out-of-Sample MAE (26w Holdout)", ds_id=DS_FCM, ds_caption="Forecast_Metrics",
           col_defs=[cm("Target"),cm("Model"),cm("MAE"),cm("Is_Best_Model")], instances=[inst("Target","None","none:Target:nk"),inst("Model","None","none:Model:nk"),inst("MAE","Sum","sum:MAE:qk","quantitative"),inst("Is_Best_Model","None","none:Is_Best_Model:nk")],
           cols_expr=f"[{DS_FCM}].[sum:MAE:qk]", rows_expr=f"[{DS_FCM}].[none:Model:nk]", mark_class="Bar", encodings=[("color", f"[{DS_FCM}].[none:Is_Best_Model:nk]")],
           filters=[{"column":f"[{DS_FCM}].[none:Target:nk]","level":"[none:Target:nk]","member":'"Global Weekly Cases"'}],
           sorts=[{"dimension":f"[{DS_FCM}].[none:Model:nk]","measure":f"[{DS_FCM}].[sum:MAE:qk]","shelf":"rows","direction":"ASC"}])
    add_ws(name="WS_39_Decline_From_Peak", title="Top 15 Countries: % Change from 4w Rolling Peak", ds_id=DS_COUNTRY, ds_caption="Country_Stats",
           col_defs=[cc("Country"),cc("Decline_From_Peak_Pct"),cc("Peak_4w_Avg_Cases"),cc("is_conveyance")], instances=[inst("Country","None","none:Country:nk"),inst("Decline_From_Peak_Pct","Sum","sum:Decline_From_Peak_Pct:qk","quantitative"),inst("is_conveyance","None","none:is_conveyance:nk")],
           cols_expr=f"[{DS_COUNTRY}].[sum:Decline_From_Peak_Pct:qk]", rows_expr=f"[{DS_COUNTRY}].[none:Country:nk]", mark_class="Bar", mark_color=PALETTE["pass_green"],
           filters=[{"column":f"[{DS_COUNTRY}].[none:is_conveyance:nk]","level":"[none:is_conveyance:nk]","member":"false"},{"column":f"[{DS_COUNTRY}].[none:Country:nk]","level":"[none:Country:nk]","top_n_count":15,"top_n_expr":"SUM([Peak_4w_Avg_Cases])"}])
    add_ws(name="WS_40_DQ_Status_Counts", title="Data Quality Checks by Status", ds_id=DS_DQ, ds_caption="Data_Quality",
           col_defs=[cdq("Status"),cdq("Check_ID")], instances=[inst("Status","None","none:Status:nk"),inst("Check_ID","Count","cnt:Check_ID:qk","quantitative")],
           cols_expr=f"[{DS_DQ}].[none:Status:nk]", rows_expr=f"[{DS_DQ}].[cnt:Check_ID:qk]", mark_class="Bar", encodings=[("color", f"[{DS_DQ}].[none:Status:nk]")], show_labels=True)
    add_ws(name="WS_41_DQ_Matrix", title="Data Quality Governance Matrix (17 Checks)", ds_id=DS_DQ, ds_caption="Data_Quality",
           col_defs=[cdq("Check_ID"),cdq("Category"),cdq("Check_Name"),cdq("Metric_Value"),cdq("Status")],
           instances=[inst("Check_ID","None","none:Check_ID:nk"),inst("Category","None","none:Category:nk"),inst("Check_Name","None","none:Check_Name:nk"),inst("Metric_Value","None","none:Metric_Value:nk"),inst("Status","None","none:Status:nk")],
           rows_expr=f"([{DS_DQ}].[none:Check_ID:nk] / ([{DS_DQ}].[none:Category:nk] / ([{DS_DQ}].[none:Check_Name:nk] / [{DS_DQ}].[none:Metric_Value:nk])))",
           cols_expr=f"[{DS_DQ}].[none:Status:nk]", mark_class="Square", encodings=[("color", f"[{DS_DQ}].[none:Status:nk]")])
    add_ws(name="WS_42_Reporting_Completeness", title="WHO Reporting Completeness % by Year & Region", ds_id=DS_COV, ds_caption="Reporting_Coverage",
           col_defs=[ccov("Year"),ccov("WHO_region_clean"),ccov("Cases_Reporting_Pct")], instances=[inst("Year","None","none:Year:ok","ordinal"),inst("WHO_region_clean","None","none:WHO_region_clean:nk"),inst("Cases_Reporting_Pct","Avg","avg:Cases_Reporting_Pct:qk","quantitative")],
           cols_expr=f"[{DS_COV}].[none:Year:ok]", rows_expr=f"[{DS_COV}].[none:WHO_region_clean:nk]", mark_class="Square", encodings=[("color", f"[{DS_COV}].[avg:Cases_Reporting_Pct:qk]")], show_labels=True)
    return w_names
