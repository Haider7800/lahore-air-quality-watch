"""Checks that cleaning, daily means, health bands, and coverage rules stay honest."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from aq_pipeline import clean_measurements, daily_from_hourly, to_hourly  # noqa: E402
from health_bands import classify_daily_pm25  # noqa: E402
from places import assign_place  # noqa: E402


def test_negative_and_sentinel_values_are_removed():
    frame = pd.DataFrame(
        {
            "sensors_id": [1, 1, 1],
            "parameter": ["pm25", "pm25", "pm25"],
            "datetime": [
                "2024-01-01T00:00:00Z",
                "2024-01-01T01:00:00Z",
                "2024-01-01T02:00:00Z",
            ],
            "value": [12.0, -999.0, -1.0],
            "lat": [31.5, 31.5, 31.5],
            "lon": [74.3, 74.3, 74.3],
            "location": ["Lahore", "Lahore", "Lahore"],
        }
    )
    clean, audit = clean_measurements(frame)
    assert audit["dropped_negative_or_sentinel"] == 2
    assert list(clean["value"]) == [12.0]


def test_daily_mean_requires_eighteen_hours():
    hours = pd.date_range("2024-01-01", periods=20, freq="h", tz="Asia/Karachi")
    hourly = pd.DataFrame({"datetime_local": hours[:17], "value": [10.0] * 17, "n_raw": [1] * 17})
    daily = daily_from_hourly(hourly)
    assert bool(daily.loc[daily["date"].astype(str) == "2024-01-01", "complete"].iloc[0]) is False
    hourly_ok = pd.DataFrame({"datetime_local": hours[:18], "value": [20.0] * 18, "n_raw": [1] * 18})
    daily_ok = daily_from_hourly(hourly_ok)
    assert bool(daily_ok.iloc[0]["complete"]) is True


def test_hourly_mean_uses_karachi_clock():
    frame = pd.DataFrame(
        {
            "parameter": ["pm25", "pm25"],
            "datetime_local": pd.to_datetime(["2024-01-01T00:10:00+05:00", "2024-01-01T00:40:00+05:00"]),
            "value": [10.0, 30.0],
        }
    )
    hourly = to_hourly(frame, "pm25")
    assert len(hourly) == 1
    assert float(hourly.iloc[0]["value"]) == 20.0


def test_health_bands_use_epa_2024_breakpoints():
    assert classify_daily_pm25(9.0)["category"] == "Good"
    assert classify_daily_pm25(9.1)["category"] == "Moderate"
    assert classify_daily_pm25(55.5)["category"] == "Unhealthy"
    assert classify_daily_pm25(225.5)["category"] == "Hazardous"


def test_place_label_does_not_invent_a_distant_town():
    labelled = assign_place("Remote monitor", 25.0, 62.0)
    assert labelled["place_method"].startswith("station name")


def test_name_match_is_rejected_when_coordinates_are_far_away():
    labelled = assign_place("Bagh Ibn e Qasim", 24.8319874, 66.9968234)
    assert labelled["place"] == "Karachi"


def test_built_locations_have_real_measurements_only():
    locations = json.loads((ROOT / "public" / "data" / "locations.json").read_text(encoding="utf-8"))
    summary = json.loads((ROOT / "public" / "data" / "summary.json").read_text(encoding="utf-8"))
    assert len(locations) == summary["coverage"]["stations_with_pm25"]
    assert len(locations) > 3
    for station in locations:
        assert station["pm25"]["hourly_rows"] > 0
        assert station["pm25"]["first_hour_local"]
        assert station["pm25"]["last_hour_local"]
        series = ROOT / "public" / "data" / "series" / f"{station['location_id']}.json"
        assert series.exists()
    note = summary["coverage"]["note"].lower()
    assert "no monitor" in note or "without a monitor" in note


def test_forecast_metrics_are_from_held_out_hours():
    summary = json.loads((ROOT / "public" / "data" / "summary.json").read_text(encoding="utf-8"))
    day = summary["forecast"]["day_ahead"]
    assert day["split"]["test_first"].startswith("2024-")
    assert day["test_metrics"]["ridge"]["n"] > 1000
    assert day["test_metrics"]["ridge"]["mae"] > 0
    assert day["test_metrics"]["persistence"]["mae"] > 0
