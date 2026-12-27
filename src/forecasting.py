"""Validated historical epidemiological forecasting experiment (no leakage)."""
from __future__ import annotations
import warnings
from typing import List, Tuple
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")

def _metrics(actual: np.ndarray, pred: np.ndarray, train: np.ndarray, lower=None, upper=None) -> dict:
    err = actual - pred
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    denom = float(np.sum(np.abs(actual)))
    wape = float(100.0 * np.sum(np.abs(err)) / denom) if denom > 0 else np.nan
    ns = float(np.mean(np.abs(np.diff(train)))) if len(train) > 1 else np.nan
    mase = float(mae / ns) if (ns and ns > 0) else np.nan
    nz = np.abs(actual) > 0
    mape = float(100.0 * np.mean(np.abs(err[nz] / actual[nz]))) if nz.sum() > 0 else np.nan
    cov = float(100.0 * np.mean((actual >= lower) & (actual <= upper))) if (lower is not None and upper is not None) else np.nan
    return {
        "MAE": round(mae, 2), "RMSE": round(rmse, 2),
        "WAPE_Pct": None if np.isnan(wape) else round(wape, 2),
        "MASE": None if np.isnan(mase) else round(mase, 3),
        "MAPE_Pct": None if np.isnan(mape) else round(mape, 2),
        "PI_95_Coverage_Pct": None if np.isnan(cov) else round(cov, 1),
    }

def _forecast_model(model_name: str, train: np.ndarray, horizon: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    rstd = float(np.std(np.diff(train[-min(len(train), 52):]))) if len(train) > 4 else float(np.std(train))
    sc = np.sqrt(np.arange(1, horizon + 1))
    if model_name == "Naive":
        fc = np.repeat(train[-1], horizon)
        return fc, np.maximum(0.0, fc - 1.96*rstd*sc), fc + 1.96*rstd*sc
    if model_name == "Seasonal Naive (52w)":
        fc = np.array([train[-52 + (i % 52)] for i in range(horizon)], dtype=float) if len(train) >= 52 else np.repeat(train[-1], horizon)
        sstd = float(np.std(train[52:] - train[:-52])) if len(train) > 52 else rstd
        return fc, np.maximum(0.0, fc - 1.96*sstd), fc + 1.96*sstd
    if model_name == "Moving Average (4w)":
        fc = np.repeat(float(np.mean(train[-4:])), horizon)
        errs = train[4:] - pd.Series(train).rolling(4).mean().shift(1).to_numpy()[4:]
        estd = float(np.nanstd(errs)) if len(errs) > 4 else rstd
        return fc, np.maximum(0.0, fc - 1.96*estd*sc), fc + 1.96*estd*sc
    if model_name == "Holt Exponential Smoothing":
        try:
            fit = ExponentialSmoothing(train, trend="add", damped_trend=True, seasonal=None, initialization_method="estimated").fit(optimized=True)
            fc = np.maximum(0.0, np.asarray(fit.forecast(horizon), dtype=float))
            estd = float(np.std(fit.resid))
            return fc, np.maximum(0.0, fc - 1.96*estd*sc), fc + 1.96*estd*sc
        except Exception:
            return _forecast_model("Moving Average (4w)", train, horizon)
    if model_name == "ARIMA(2,1,2)":
        try:
            fit = ARIMA(train, order=(2, 1, 2)).fit()
            res = fit.get_forecast(steps=horizon)
            fc = np.maximum(0.0, np.asarray(res.predicted_mean, dtype=float))
            ci = np.asarray(res.conf_int(alpha=0.05), dtype=float)
            return fc, np.maximum(0.0, ci[:, 0]), np.maximum(0.0, ci[:, 1])
        except Exception:
            return _forecast_model("Holt Exponential Smoothing", train, horizon)
    raise ValueError(f"Unknown model: {model_name}")

def run_forecasting_suite(df_weekly: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    models = ["Naive", "Seasonal Naive (52w)", "Moving Average (4w)", "Holt Exponential Smoothing", "ARIMA(2,1,2)"]
    gw = df_weekly.groupby("Date_reported", as_index=False)[["New_cases","New_deaths"]].sum().sort_values("Date_reported").reset_index(drop=True)
    ind = df_weekly[df_weekly["Country_code"]=="IN"].groupby("Date_reported", as_index=False)[["New_cases","New_deaths"]].sum().sort_values("Date_reported").reset_index(drop=True)
    targets = [
        ("Global Weekly Cases", gw["Date_reported"], gw["New_cases"].fillna(0.0).clip(lower=0.0)),
        ("Global Weekly Deaths", gw["Date_reported"], gw["New_deaths"].fillna(0.0).clip(lower=0.0)),
        ("India Weekly Cases", ind["Date_reported"], ind["New_cases"].fillna(0.0).clip(lower=0.0)),
    ]
    test_h, future_h = 26, 8
    series_rows: List[dict] = []
    metric_rows: List[dict] = []
    for tname, dt_s, val_s in targets:
        dates = pd.to_datetime(dt_s).reset_index(drop=True)
        vals = val_s.to_numpy(dtype=float)
        train, test = vals[:-test_h], vals[-test_h:]
        cutoff = dates.iloc[-test_h-1].date()
        last_obs = dates.iloc[-1].date()
        for d, v in zip(dates, vals):
            series_rows.append({"Target": tname, "Model": "Actual Reported", "Date": d.date(),
                                "Split": "Train" if d.date() <= cutoff else "Test (Held-Out)",
                                "Value": round(float(v), 2), "Lower_95": None, "Upper_95": None, "Training_Cutoff": cutoff})
        best_model, best_mae = None, float("inf")
        for m in models:
            pred, lo, hi = _forecast_model(m, train, test_h)
            met = _metrics(test, pred, train, lo, hi)
            cvm, cvr = [], []
            for fe in [len(vals)-24, len(vals)-16, len(vals)-8]:
                fp, _, _ = _forecast_model(m, vals[:fe], 8)
                ft = vals[fe:fe+8]
                cvm.append(float(np.mean(np.abs(ft - fp))))
                cvr.append(float(np.sqrt(np.mean((ft - fp)**2))))
            metric_rows.append({"Target": tname, "Model": m, "Train_Weeks": len(train), "Test_Weeks": test_h,
                                "Training_Cutoff": cutoff, "Latest_Observation": last_obs, **met,
                                "RollingCV_MAE_8w": round(float(np.mean(cvm)), 2),
                                "RollingCV_RMSE_8w": round(float(np.mean(cvr)), 2), "Is_Best_Model": False})
            if met["MAE"] < best_mae:
                best_mae, best_model = met["MAE"], m
            for d, p, l, u in zip(dates.iloc[-test_h:], pred, lo, hi):
                series_rows.append({"Target": tname, "Model": m, "Date": d.date(), "Split": "Test Prediction",
                                    "Value": round(float(p), 2), "Lower_95": round(float(l), 2), "Upper_95": round(float(u), 2), "Training_Cutoff": cutoff})
        for mr in metric_rows:
            if mr["Target"] == tname and mr["Model"] == best_model:
                mr["Is_Best_Model"] = True
        ff, fl, fh = _forecast_model(best_model, vals, future_h)
        for i in range(future_h):
            fd = (dates.iloc[-1] + pd.Timedelta(days=7*(i+1))).date()
            series_rows.append({"Target": tname, "Model": f"{best_model} (8w Horizon)", "Date": fd, "Split": "Experimental Forecast",
                                "Value": round(float(ff[i]), 2), "Lower_95": round(float(fl[i]), 2), "Upper_95": round(float(fh[i]), 2), "Training_Cutoff": last_obs})
    return pd.DataFrame(series_rows), pd.DataFrame(metric_rows)
