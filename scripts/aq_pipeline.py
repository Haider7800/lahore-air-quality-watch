"""Cleaning, aggregation, and evaluation helpers for Lahore Air Quality Watch.

Every statistic written by the build script is computed here from downloaded
measurements. Nothing in this module invents readings.
"""

from __future__ import annotations

import gzip
import io
from pathlib import Path

import numpy as np
import pandas as pd

LOCAL_TZ = "Asia/Karachi"
MIN_HOURS_FOR_DAILY_MEAN = 18
SPIKE_THRESHOLD_UGM3 = 150.0  # operational watch threshold, not a regulatory finding
RIDGE_LAMBDAS = (0.1, 1.0, 10.0, 100.0)


def read_openaq_csv_gz(path: Path) -> pd.DataFrame:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return pd.read_csv(handle)


def load_location_raw(raw_root: Path, location_id: int) -> pd.DataFrame:
    folder = raw_root / "records" / "csv.gz" / f"locationid={location_id}"
    files = sorted(folder.rglob("*.csv.gz"))
    if not files:
        raise FileNotFoundError(f"No raw files for location {location_id} under {folder}")
    frames = [read_openaq_csv_gz(path) for path in files]
    frame = pd.concat(frames, ignore_index=True)
    frame["source_file_count"] = len(files)
    return frame


def clean_measurements(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Drop unusable rows and record how many rows each rule removed."""
    raw_rows = int(len(frame))
    work = frame.copy()
    work["value"] = pd.to_numeric(work["value"], errors="coerce")
    work["datetime"] = pd.to_datetime(work["datetime"], utc=True, errors="coerce")
    missing_value = int(work["value"].isna().sum())
    missing_time = int(work["datetime"].isna().sum())
    work = work.dropna(subset=["value", "datetime"])

    negative = int((work["value"] < 0).sum())
    work = work[work["value"] >= 0]

    # OpenAQ StateAir feeds use -999 for missing. Those are already removed by
    # the negative filter. Keep high reported values; they occur in smog episodes.
    work["datetime_local"] = work["datetime"].dt.tz_convert(LOCAL_TZ)
    work = work.sort_values("datetime_local")
    duplicate_mask = work.duplicated(subset=["sensors_id", "parameter", "datetime_local"], keep="last")
    duplicates = int(duplicate_mask.sum())
    work = work.loc[~duplicate_mask].copy()

    audit = {
        "raw_rows": raw_rows,
        "dropped_missing_value_or_time": missing_value + missing_time,
        "dropped_negative_or_sentinel": negative,
        "dropped_duplicate_sensor_timestamps": duplicates,
        "clean_rows": int(len(work)),
    }
    return work, audit


def to_hourly(frame: pd.DataFrame, parameter: str) -> pd.DataFrame:
    subset = frame[frame["parameter"] == parameter].copy()
    if subset.empty:
        return pd.DataFrame(columns=["datetime_local", "value", "n_raw"])
    subset["hour"] = subset["datetime_local"].dt.floor("h")
    hourly = (
        subset.groupby("hour", as_index=False)
        .agg(value=("value", "mean"), n_raw=("value", "size"))
        .rename(columns={"hour": "datetime_local"})
        .sort_values("datetime_local")
    )
    return hourly


def daily_from_hourly(hourly: pd.DataFrame) -> pd.DataFrame:
    if hourly.empty:
        return pd.DataFrame(columns=["date", "mean", "median", "max", "hours"])
    work = hourly.copy()
    work["date"] = work["datetime_local"].dt.tz_convert(LOCAL_TZ).dt.date
    daily = work.groupby("date", as_index=False).agg(
        mean=("value", "mean"),
        median=("value", "median"),
        max=("value", "max"),
        hours=("value", "size"),
    )
    daily["complete"] = daily["hours"] >= MIN_HOURS_FOR_DAILY_MEAN
    return daily


def series_summary(hourly: pd.DataFrame, daily: pd.DataFrame) -> dict:
    complete = daily[daily["complete"]]
    return {
        "hourly_rows": int(len(hourly)),
        "first_hour_local": hourly["datetime_local"].min().isoformat() if len(hourly) else None,
        "last_hour_local": hourly["datetime_local"].max().isoformat() if len(hourly) else None,
        "daily_rows": int(len(daily)),
        "complete_days": int(complete.shape[0]),
        "mean_hourly_ugm3": round(float(hourly["value"].mean()), 2) if len(hourly) else None,
        "median_hourly_ugm3": round(float(hourly["value"].median()), 2) if len(hourly) else None,
        "mean_complete_day_ugm3": round(float(complete["mean"].mean()), 2) if len(complete) else None,
        "median_complete_day_ugm3": round(float(complete["mean"].median()), 2) if len(complete) else None,
        "max_hourly_ugm3": round(float(hourly["value"].max()), 2) if len(hourly) else None,
        "hours_at_or_above_150": int((hourly["value"] >= SPIKE_THRESHOLD_UGM3).sum()) if len(hourly) else 0,
    }


def hour_of_day_profile(hourly: pd.DataFrame) -> list[dict]:
    work = hourly.copy()
    work["hour"] = work["datetime_local"].dt.tz_convert(LOCAL_TZ).dt.hour
    rows = []
    for hour, group in work.groupby("hour"):
        rows.append(
            {
                "hour": int(hour),
                "n": int(len(group)),
                "median": round(float(group["value"].median()), 2),
                "mean": round(float(group["value"].mean()), 2),
                "p25": round(float(group["value"].quantile(0.25)), 2),
                "p75": round(float(group["value"].quantile(0.75)), 2),
            }
        )
    return rows


def month_profile(daily: pd.DataFrame) -> list[dict]:
    complete = daily[daily["complete"]].copy()
    complete["month"] = pd.to_datetime(complete["date"]).dt.month
    rows = []
    for month, group in complete.groupby("month"):
        rows.append(
            {
                "month": int(month),
                "n_days": int(len(group)),
                "median": round(float(group["mean"].median()), 2),
                "mean": round(float(group["mean"].mean()), 2),
                "p25": round(float(group["mean"].quantile(0.25)), 2),
                "p75": round(float(group["mean"].quantile(0.75)), 2),
            }
        )
    return rows


def season_profile(daily: pd.DataFrame) -> list[dict]:
    complete = daily[daily["complete"]].copy()
    month = pd.to_datetime(complete["date"]).dt.month
    season = np.where(
        month.isin([12, 1, 2]),
        "Winter (Dec-Feb)",
        np.where(
            month.isin([3, 4, 5]),
            "Spring (Mar-May)",
            np.where(month.isin([6, 7, 8, 9]), "Monsoon (Jun-Sep)", "Autumn (Oct-Nov)"),
        ),
    )
    complete["season"] = season
    order = ["Winter (Dec-Feb)", "Spring (Mar-May)", "Monsoon (Jun-Sep)", "Autumn (Oct-Nov)"]
    rows = []
    for name in order:
        group = complete[complete["season"] == name]
        if group.empty:
            continue
        rows.append(
            {
                "season": name,
                "n_days": int(len(group)),
                "median": round(float(group["mean"].median()), 2),
                "mean": round(float(group["mean"].mean()), 2),
            }
        )
    return rows


def monthly_means(daily: pd.DataFrame) -> list[dict]:
    complete = daily[daily["complete"]].copy()
    complete["month"] = pd.to_datetime(complete["date"]).dt.to_period("M").astype(str)
    rows = []
    for month, group in complete.groupby("month"):
        rows.append(
            {
                "month": month,
                "n_days": int(len(group)),
                "mean": round(float(group["mean"].mean()), 2),
                "median": round(float(group["mean"].median()), 2),
            }
        )
    return rows


def peak_hour(profile: list[dict]) -> dict | None:
    if not profile:
        return None
    return max(profile, key=lambda row: row["median"])


def peak_month(profile: list[dict]) -> dict | None:
    if not profile:
        return None
    return max(profile, key=lambda row: row["median"])


def _feature_frame(hourly: pd.DataFrame, horizon_hours: int = 1) -> pd.DataFrame:
    series = hourly.set_index("datetime_local")["value"].sort_index()
    # Reindex to a continuous hourly clock so lag features cannot jump over gaps.
    full_index = pd.date_range(series.index.min(), series.index.max(), freq="h", tz=series.index.tz)
    series = series.reindex(full_index)
    frame = pd.DataFrame({"pm25": series})
    frame["lag1"] = frame["pm25"].shift(1)
    frame["lag2"] = frame["pm25"].shift(2)
    frame["lag3"] = frame["pm25"].shift(3)
    frame["lag24"] = frame["pm25"].shift(24)
    frame["roll24"] = frame["pm25"].rolling(24, min_periods=24).mean()
    target_time = frame.index + pd.Timedelta(hours=horizon_hours)
    frame["target"] = frame["pm25"].shift(-horizon_hours)
    frame["target_time"] = target_time
    local_target = pd.DatetimeIndex(target_time).tz_convert(LOCAL_TZ)
    hour = local_target.hour
    month = local_target.month
    frame["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    frame["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    frame["month_sin"] = np.sin(2 * np.pi * month / 12)
    frame["month_cos"] = np.cos(2 * np.pi * month / 12)
    frame["dow"] = local_target.dayofweek
    frame["target_hour"] = hour
    frame["target_month"] = month
    needed = ["lag1", "lag2", "lag3", "lag24", "roll24", "target", "pm25"]
    return frame.dropna(subset=needed)


FEATURE_COLUMNS = [
    "pm25",
    "lag1",
    "lag2",
    "lag3",
    "lag24",
    "roll24",
    "hour_sin",
    "hour_cos",
    "month_sin",
    "month_cos",
    "dow",
]


def _design_matrix(frame: pd.DataFrame) -> np.ndarray:
    values = frame[FEATURE_COLUMNS].to_numpy(dtype=float)
    intercept = np.ones((len(frame), 1))
    return np.hstack([intercept, values])


def fit_ridge(frame: pd.DataFrame, lam: float) -> np.ndarray:
    x = _design_matrix(frame)
    y = frame["target"].to_numpy(dtype=float)
    xtx = x.T @ x
    penalty = np.eye(xtx.shape[0]) * lam
    penalty[0, 0] = 0.0  # do not penalise the intercept
    return np.linalg.solve(xtx + penalty, x.T @ y)


def predict_ridge(frame: pd.DataFrame, weights: np.ndarray) -> np.ndarray:
    return _design_matrix(frame) @ weights


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    err = y_pred - y_true
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err**2)))
    ss_res = float(np.sum(err**2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot else float("nan")
    return {
        "n": int(len(y_true)),
        "mae": round(mae, 3),
        "rmse": round(rmse, 3),
        "r2": round(r2, 4),
        "bias": round(float(np.mean(err)), 3),
    }


def classification_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    y_true = y_true.astype(bool)
    y_pred = y_pred.astype(bool)
    tp = int(np.sum(y_true & y_pred))
    fp = int(np.sum(~y_true & y_pred))
    fn = int(np.sum(y_true & ~y_pred))
    tn = int(np.sum(~y_true & ~y_pred))
    precision = tp / (tp + fp) if (tp + fp) else None
    recall = tp / (tp + fn) if (tp + fn) else None
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision is not None and recall is not None and (precision + recall)
        else None
    )
    return {
        "n": int(len(y_true)),
        "positives": int(np.sum(y_true)),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": None if precision is None else round(precision, 4),
        "recall": None if recall is None else round(recall, 4),
        "f1": None if f1 is None else round(f1, 4),
    }


def _climatology_predict(train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
    table = train.groupby(["target_month", "target_hour"])["target"].median()
    fallback = float(train["target"].median())
    values = []
    for month, hour in zip(test["target_month"], test["target_hour"]):
        values.append(float(table.get((month, hour), fallback)))
    return np.asarray(values, dtype=float)


def evaluate_horizon(hourly: pd.DataFrame, horizon_hours: int) -> dict:
    frame = _feature_frame(hourly, horizon_hours=horizon_hours)
    train_end = pd.Timestamp("2024-01-01", tz=LOCAL_TZ)
    val_start = pd.Timestamp("2023-01-01", tz=LOCAL_TZ)

    train = frame[frame["target_time"] < val_start]
    val = frame[(frame["target_time"] >= val_start) & (frame["target_time"] < train_end)]
    test = frame[frame["target_time"] >= train_end]
    if train.empty or val.empty or test.empty:
        raise RuntimeError("Forecast split produced an empty train, validation, or test set")

    best_lam = None
    best_mae = None
    selection = []
    for lam in RIDGE_LAMBDAS:
        weights = fit_ridge(train, lam)
        pred = predict_ridge(val, weights)
        metrics = regression_metrics(val["target"].to_numpy(), pred)
        selection.append({"lambda": lam, **metrics})
        if best_mae is None or metrics["mae"] < best_mae:
            best_mae = metrics["mae"]
            best_lam = lam

    refit = frame[frame["target_time"] < train_end]
    weights = fit_ridge(refit, best_lam)
    test_pred = predict_ridge(test, weights)
    y_test = test["target"].to_numpy()

    persistence = test["pm25"].to_numpy()
    observed = hourly.set_index("datetime_local")["value"]
    seasonal = (test["target_time"] - pd.Timedelta(hours=24)).map(observed).to_numpy(dtype=float)
    climatology = _climatology_predict(refit, test)

    seasonal_ok = np.isfinite(seasonal)
    model_metrics = regression_metrics(y_test, test_pred)
    persistence_metrics = regression_metrics(y_test, persistence)
    seasonal_metrics = regression_metrics(y_test[seasonal_ok], seasonal[seasonal_ok])
    climatology_metrics = regression_metrics(y_test, climatology)
    skill_vs_persistence = 1.0 - (model_metrics["mae"] / persistence_metrics["mae"])
    skill_vs_climatology = 1.0 - (model_metrics["mae"] / climatology_metrics["mae"])

    spike_true = y_test >= SPIKE_THRESHOLD_UGM3
    spike_model = test_pred >= SPIKE_THRESHOLD_UGM3
    spike_persist = persistence >= SPIKE_THRESHOLD_UGM3

    trace = pd.DataFrame(
        {
            "target_time": test["target_time"].to_numpy(),
            "observed": y_test,
            "forecast": test_pred,
            "persistence": persistence,
        }
    )
    trace["date"] = pd.to_datetime(trace["target_time"]).dt.tz_convert(LOCAL_TZ).dt.date.astype(str)
    daily_trace = trace.groupby("date", as_index=False).agg(
        observed=("observed", "mean"),
        forecast=("forecast", "mean"),
        persistence=("persistence", "mean"),
        hours=("observed", "size"),
    )
    daily_trace = daily_trace[daily_trace["hours"] >= MIN_HOURS_FOR_DAILY_MEAN]

    return {
        "horizon_hours": horizon_hours,
        "split": {
            "lambda_selection_train": "target hour before 2023-01-01 Asia/Karachi",
            "lambda_selection_validation": "target hour in calendar year 2023",
            "refit": "target hour before 2024-01-01 Asia/Karachi",
            "test": "target hour on or after 2024-01-01 Asia/Karachi",
            "train_rows_for_lambda": int(len(train)),
            "validation_rows": int(len(val)),
            "refit_rows": int(len(refit)),
            "test_rows": int(len(test)),
            "test_first": pd.Timestamp(test["target_time"].min()).isoformat(),
            "test_last": pd.Timestamp(test["target_time"].max()).isoformat(),
        },
        "features": FEATURE_COLUMNS,
        "selected_lambda": best_lam,
        "lambda_selection": selection,
        "weights": {
            "intercept": round(float(weights[0]), 6),
            **{name: round(float(weight), 6) for name, weight in zip(FEATURE_COLUMNS, weights[1:])},
        },
        "test_metrics": {
            "ridge": model_metrics,
            "persistence": persistence_metrics,
            "seasonal_naive_same_hour_yesterday": seasonal_metrics,
            "month_hour_climatology": climatology_metrics,
            "mae_skill_vs_persistence": round(float(skill_vs_persistence), 4),
            "mae_skill_vs_climatology": round(float(skill_vs_climatology), 4),
        },
        "spike_metrics": {
            "ridge_forecast_ge_threshold": classification_metrics(spike_true, spike_model),
            "persistence_current_hour_ge_threshold": classification_metrics(spike_true, spike_persist),
        },
        "held_out_daily_trace": [
            {
                "date": row.date,
                "observed": round(float(row.observed), 2),
                "forecast": round(float(row.forecast), 2),
                "persistence": round(float(row.persistence), 2),
            }
            for row in daily_trace.itertuples(index=False)
        ],
    }


def evaluate_forecast(hourly: pd.DataFrame) -> dict:
    next_hour = evaluate_horizon(hourly, horizon_hours=1)
    day_ahead = evaluate_horizon(hourly, horizon_hours=24)
    return {
        "task": "Forecast Lahore PM2.5 from recent measured hours and calendar features, then flag hours at or above 150 µg/m³.",
        "station_location_id": 8664,
        "primary_horizon_hours": 24,
        "primary_reason": "A 24-hour horizon is the watch question: what will tomorrow's same hour look like? Next-hour persistence is already a strong baseline, so the day-ahead score is the harder and more useful test.",
        "spike_definition": {
            "threshold_ugm3": SPIKE_THRESHOLD_UGM3,
            "note": "An hour is labelled a spike when measured PM2.5 is at least 150 µg/m³. This is an operational watch threshold used for evaluation, not an official advisory.",
        },
        "next_hour": {k: v for k, v in next_hour.items() if k != "held_out_daily_trace"},
        "day_ahead": {k: v for k, v in day_ahead.items() if k != "held_out_daily_trace"},
        "held_out_daily_trace": day_ahead["held_out_daily_trace"],
        "next_hour_daily_trace": next_hour["held_out_daily_trace"],
    }


def downsample_daily(daily: pd.DataFrame) -> list[dict]:
    rows = []
    for row in daily.itertuples(index=False):
        rows.append(
            {
                "date": str(row.date),
                "mean": round(float(row.mean), 2),
                "hours": int(row.hours),
                "complete": bool(row.complete),
            }
        )
    return rows
