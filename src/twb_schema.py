"""Datasource, column, calculated field, and parameter definitions for EpiScope 360 TWB."""

DS_WEEKLY = "federated.episcope360weekly"
DS_COUNTRY = "federated.episcope360country"
DS_WAVES = "federated.episcope360waves"
DS_FC = "federated.episcope360forecasts"
DS_FCM = "federated.episcope360fcmetrics"
DS_DQ = "federated.episcope360dq"
DS_COV = "federated.episcope360coverage"

COLS_WEEKLY = [
    {"name": "Date_reported", "caption": "Date reported", "datatype": "date", "role": "dimension", "type": "ordinal", "remote_type": "133"},
    {"name": "Country_code", "caption": "Country code", "datatype": "string", "role": "dimension", "type": "nominal", "semantic": "[Country].[ISO3166_2]"},
    {"name": "Country", "caption": "Country", "datatype": "string", "role": "dimension", "type": "nominal", "semantic": "[Country].[Name]"},
    {"name": "WHO_region", "caption": "WHO region (raw)", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "WHO_region_clean", "caption": "WHO Region", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "WHO_region_name", "caption": "WHO Region Name", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "New_cases", "caption": "New cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Cumulative_cases", "caption": "Cumulative cases", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "20"},
    {"name": "New_deaths", "caption": "New deaths", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Cumulative_deaths", "caption": "Cumulative deaths", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "20"},
    {"name": "Year", "caption": "Year", "datatype": "integer", "role": "dimension", "type": "ordinal", "remote_type": "20"},
    {"name": "Month", "caption": "Month", "datatype": "integer", "role": "dimension", "type": "ordinal", "remote_type": "20"},
    {"name": "is_conveyance", "caption": "Is Conveyance", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "is_missing_new_cases", "caption": "Missing New Cases", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "is_missing_new_deaths", "caption": "Missing New Deaths", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "is_negative_cases_adj", "caption": "Negative Case Adj", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "is_negative_deaths_adj", "caption": "Negative Death Adj", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "Reporting_status", "caption": "Reporting Status", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Population", "caption": "Population (World Bank)", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Cases_per_100k", "caption": "Cases per 100k", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0", "remote_type": "5"},
    {"name": "Deaths_per_100k", "caption": "Deaths per 100k", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.00", "remote_type": "5"},
    {"name": "Rolling_4w_cases", "caption": "4-Week Rolling Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Rolling_4w_deaths", "caption": "4-Week Rolling Deaths", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Is_latest_snapshot", "caption": "Is Latest Snapshot", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
]

CALCS_WEEKLY = [
    {"name": "Reported_CFR", "caption": "Reported Case-Fatality Ratio", "datatype": "real", "role": "measure", "type": "quantitative", "format": "p0.00%",
     "formula": "IF SUM([New_cases]) > 0 THEN SUM([New_deaths]) / SUM([New_cases]) END"},
    {"name": "Total_Reported_Cases", "caption": "Total Reported Cases (Snapshot)", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0",
     "formula": "SUM(IF [Is_latest_snapshot] THEN [Cumulative_cases] ELSE 0 END)"},
    {"name": "Total_Reported_Deaths", "caption": "Total Reported Deaths (Snapshot)", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0",
     "formula": "SUM(IF [Is_latest_snapshot] THEN [Cumulative_deaths] ELSE 0 END)"},
    {"name": "Reporting_Entities", "caption": "Reporting Countries & Territories", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0",
     "formula": "COUNTD(IF NOT [is_conveyance] THEN [Country] END)"},
    {"name": "Reporting_Completeness", "caption": "Case Reporting Completeness %", "datatype": "real", "role": "measure", "type": "quantitative", "format": "p0.0%",
     "formula": "SUM(IF NOT [is_missing_new_cases] THEN 1 ELSE 0 END) / COUNT([Date_reported])"},
    {"name": "Dynamic_Measure", "caption": "Dynamic Selected Measure", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0",
     "formula": 'CASE [Parameters].[Param_Measure] WHEN "Reported Cases" THEN SUM([New_cases]) WHEN "Reported Deaths" THEN SUM([New_deaths]) WHEN "Cases per 100k" THEN SUM([Cases_per_100k]) WHEN "Deaths per 100k" THEN SUM([Deaths_per_100k]) END'},
    {"name": "India_Comparison_Group", "caption": "India vs SEARO vs World", "datatype": "string", "role": "dimension", "type": "nominal",
     "formula": 'IF [Country_code] = "IN" THEN "India" ELSEIF [WHO_region_clean] = "SEARO" THEN "SEARO (excl. India)" ELSE "Rest of World" END'},
    {"name": "Selected_Country_Role", "caption": "Country Comparison Role", "datatype": "string", "role": "dimension", "type": "nominal",
     "formula": 'IF [Country] = [Parameters].[Param_Primary_Country] THEN "Primary" ELSEIF [Country] = [Parameters].[Param_Comp_Country] THEN "Comparison" ELSE "Other" END'},
    {"name": "Neg_Case_Adj_Count", "caption": "Negative Case Adjustments", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0",
     "formula": "SUM(IF [is_negative_cases_adj] THEN 1 ELSE 0 END)"},
    {"name": "Neg_Death_Adj_Count", "caption": "Negative Death Adjustments", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0",
     "formula": "SUM(IF [is_negative_deaths_adj] THEN 1 ELSE 0 END)"},
]

COLS_COUNTRY = [
    {"name": "Country_code", "caption": "Country code", "datatype": "string", "role": "dimension", "type": "nominal", "semantic": "[Country].[ISO3166_2]"},
    {"name": "Country", "caption": "Country", "datatype": "string", "role": "dimension", "type": "nominal", "semantic": "[Country].[Name]"},
    {"name": "WHO_region_clean", "caption": "WHO Region", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "is_conveyance", "caption": "Is Conveyance", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
    {"name": "Latest_Cumulative_Cases", "caption": "Cumulative Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Latest_Cumulative_Deaths", "caption": "Cumulative Deaths", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "CFR_Pct", "caption": "CFR (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.00"%"', "remote_type": "5"},
    {"name": "Population", "caption": "Population", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Cases_per_100k", "caption": "Cases per 100k", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0", "remote_type": "5"},
    {"name": "Deaths_per_100k", "caption": "Deaths per 100k", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0", "remote_type": "5"},
    {"name": "Global_Case_Share_Pct", "caption": "Global Case Share (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.00"%"', "remote_type": "5"},
    {"name": "Global_Death_Share_Pct", "caption": "Global Death Share (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.00"%"', "remote_type": "5"},
    {"name": "Decline_From_Peak_Pct", "caption": "Change from Peak (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "Peak_4w_Avg_Cases", "caption": "Peak 4w Avg Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Recent_4w_Avg_Cases", "caption": "Recent 4w Avg Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Case_Completeness_Pct", "caption": "Case Completeness (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "CFR_Outlier_Flag", "caption": "CFR Outlier Status", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "CFR_Robust_Z", "caption": "CFR Robust Z-Score", "datatype": "real", "role": "measure", "type": "quantitative", "format": "0.00", "remote_type": "5"},
]

COLS_WAVES = [
    {"name": "Scope_Type", "caption": "Scope Type", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Scope_Name", "caption": "Scope Name", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Wave_Label", "caption": "Wave", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Start_Date", "caption": "Start Date", "datatype": "date", "role": "dimension", "type": "ordinal", "remote_type": "133"},
    {"name": "Peak_Date", "caption": "Peak Date", "datatype": "date", "role": "dimension", "type": "ordinal", "remote_type": "133"},
    {"name": "Duration_Weeks", "caption": "Duration (Weeks)", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "20"},
    {"name": "Peak_Weekly_Cases_Raw", "caption": "Peak Weekly Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Peak_Weekly_Deaths", "caption": "Peak Weekly Deaths", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Wave_Total_Cases", "caption": "Wave Total Cases", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Wave_Total_Deaths", "caption": "Wave Total Deaths", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Wave_CFR_Pct", "caption": "Wave CFR (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.00"%"', "remote_type": "5"},
]

COLS_FC = [
    {"name": "Target", "caption": "Forecast Target", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Model", "caption": "Model", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Date", "caption": "Date", "datatype": "date", "role": "dimension", "type": "ordinal", "remote_type": "133"},
    {"name": "Split", "caption": "Split", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Value", "caption": "Value", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Lower_95", "caption": "Lower 95% PI", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
    {"name": "Upper_95", "caption": "Upper 95% PI", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "5"},
]

COLS_FCM = [
    {"name": "Target", "caption": "Target", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Model", "caption": "Model", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "MAE", "caption": "MAE", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0", "remote_type": "5"},
    {"name": "RMSE", "caption": "RMSE", "datatype": "real", "role": "measure", "type": "quantitative", "format": "#,##0.0", "remote_type": "5"},
    {"name": "WAPE_Pct", "caption": "WAPE (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "MASE", "caption": "MASE", "datatype": "real", "role": "measure", "type": "quantitative", "format": "0.000", "remote_type": "5"},
    {"name": "PI_95_Coverage_Pct", "caption": "95% PI Coverage (%)", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "Is_Best_Model", "caption": "Best Model", "datatype": "boolean", "role": "dimension", "type": "nominal", "remote_type": "11"},
]

COLS_DQ = [
    {"name": "Check_ID", "caption": "Check ID", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Category", "caption": "Category", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Check_Name", "caption": "Check Name", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Metric_Value", "caption": "Metric Value", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Status", "caption": "Status", "datatype": "string", "role": "dimension", "type": "nominal"},
]

COLS_COV = [
    {"name": "Year", "caption": "Year", "datatype": "integer", "role": "dimension", "type": "ordinal", "remote_type": "20"},
    {"name": "WHO_region_clean", "caption": "WHO Region", "datatype": "string", "role": "dimension", "type": "nominal"},
    {"name": "Total_Records", "caption": "Total Records", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "20"},
    {"name": "Cases_Reporting_Pct", "caption": "Cases Reporting %", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "Deaths_Reporting_Pct", "caption": "Deaths Reporting %", "datatype": "real", "role": "measure", "type": "quantitative", "format": '0.0"%"', "remote_type": "5"},
    {"name": "Negative_Case_Adj", "caption": "Negative Case Adj", "datatype": "integer", "role": "measure", "type": "quantitative", "format": "#,##0", "remote_type": "20"},
]

PARAMS = [
    {"name": "Param_Top_N", "caption": "Top N Countries", "datatype": "integer", "domain_type": "range", "value": "15", "min": 5, "max": 30, "step": 1},
    {"name": "Param_Measure", "caption": "Measure Selector", "datatype": "string", "domain_type": "list", "value": '"Reported Cases"',
     "members": ['"Reported Cases"', '"Reported Deaths"', '"Cases per 100k"', '"Deaths per 100k"']},
    {"name": "Param_Primary_Country", "caption": "Primary Country", "datatype": "string", "domain_type": "any", "value": '"India"'},
    {"name": "Param_Comp_Country", "caption": "Comparison Country", "datatype": "string", "domain_type": "any", "value": '"United States of America"'},
    {"name": "Param_Min_Cases", "caption": "Min Case Threshold (CFR)", "datatype": "integer", "domain_type": "range", "value": "10000", "min": 1000, "max": 500000, "step": 5000},
    {"name": "Param_Forecast_Target", "caption": "Forecast Target", "datatype": "string", "domain_type": "list", "value": '"Global Weekly Cases"',
     "members": ['"Global Weekly Cases"', '"Global Weekly Deaths"', '"India Weekly Cases"']},
]

NAV_TARGETS = [
    ("01 Exec", "DB_01_Executive_Command"),
    ("02 Trans", "DB_02_Transmission_Intel"),
    ("03 Mort", "DB_03_Mortality_Severity"),
    ("04 Region", "DB_04_WHO_Regional_Intel"),
    ("05 Bench", "DB_05_Country_Benchmarking"),
    ("06 India", "DB_06_India_Intelligence"),
    ("07 Waves", "DB_07_Pandemic_Waves"),
    ("08 Geo", "DB_08_Geographic_Risk"),
    ("09 Stats", "DB_09_Statistical_Anomalies"),
    ("10 Fcst", "DB_10_Historical_Forecasting"),
    ("11 Trend", "DB_11_Trend_Decline"),
    ("12 DQ", "DB_12_Data_Quality_Gov"),
]
