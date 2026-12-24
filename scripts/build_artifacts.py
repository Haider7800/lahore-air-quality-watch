#!/usr/bin/env python3
"""Build the JSON artefacts consumed by the static site.

Run after the OpenAQ download. Every number written here comes from the
downloaded measurement files or from Explorer metadata fetched for those
location IDs.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from aq_pipeline import (
    MIN_HOURS_FOR_DAILY_MEAN,
    SPIKE_THRESHOLD_UGM3,
    clean_measurements,
    daily_from_hourly,
    downsample_daily,
    evaluate_forecast,
    hour_of_day_profile,
    load_location_raw,
    month_profile,
    monthly_means,
    peak_hour,
    peak_month,
    season_profile,
    series_summary,
    to_hourly,
)
from health_bands import classify_daily_pm25
from places import assign_place, haversine_km

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "openaq"
PROCESSED_DIR = ROOT / "data" / "processed"
PUBLIC_DATA = ROOT / "public" / "data"
SERIES_DIR = PUBLIC_DATA / "series"
CATALOG = PROCESSED_DIR / "pakistan_s3_locations.csv"
EXPLORER = PROCESSED_DIR / "explorer_metadata.csv"

REFERENCE_IDS = {
    8664: "Lahore",
    8156: "Karachi",
    8634: "Islamabad",
    8088: "Peshawar",
}
MOVE_KM = 40.0


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")


def write_json_pretty(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_catalog() -> list[dict]:
    explorer = {}
    if EXPLORER.exists():
        with EXPLORER.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                explorer[int(row["location_id"])] = row
    rows = []
    with CATALOG.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            location_id = int(row["location_id"])
            meta = explorer.get(location_id, {})
            rows.append(
                {
                    "location_id": location_id,
                    "archive_name": row["archive_name"],
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "explorer_name": meta.get("explorer_name") or row["archive_name"],
                    "locality": meta.get("locality") or "",
                    "provider": meta.get("provider") or "",
                    "owner": meta.get("owner") or "",
                    "is_monitor": meta.get("is_monitor") == "true",
                    "license": license_label(meta.get("licenses_raw") or ""),
                    "explorer_url": meta.get("explorer_url")
                    or f"https://explore.openaq.org/locations/{location_id}",
                    "country": meta.get("country") or "",
                }
            )
    return rows


def license_label(raw: str) -> str:
    if not raw or raw == "null":
        return "Not listed on OpenAQ Explorer"
    return raw.split(";")[0].strip()


def coordinate_segments(clean: pd.DataFrame) -> list[dict]:
    if clean.empty:
        return []
    work = clean.dropna(subset=["lat", "lon"]).sort_values("datetime_local")
    if work.empty:
        return []
    segments = []
    start_lat = float(work.iloc[0]["lat"])
    start_lon = float(work.iloc[0]["lon"])
    start_name = str(work.iloc[0]["location"])
    start_time = work.iloc[0]["datetime_local"]
    last_time = start_time
    last_lat, last_lon, last_name = start_lat, start_lon, start_name
    for row in work.itertuples(index=False):
        lat = float(row.lat)
        lon = float(row.lon)
        if haversine_km(start_lat, start_lon, lat, lon) > MOVE_KM:
            segments.append(
                {
                    "name": last_name,
                    "latitude": last_lat,
                    "longitude": last_lon,
                    "first_hour_local": pd.Timestamp(start_time).isoformat(),
                    "last_hour_local": pd.Timestamp(last_time).isoformat(),
                }
            )
            start_lat, start_lon, start_name = lat, lon, str(row.location)
            start_time = row.datetime_local
        last_time = row.datetime_local
        last_lat, last_lon, last_name = lat, lon, str(row.location)
    segments.append(
        {
            "name": last_name,
            "latitude": last_lat,
            "longitude": last_lon,
            "first_hour_local": pd.Timestamp(start_time).isoformat(),
            "last_hour_local": pd.Timestamp(last_time).isoformat(),
        }
    )
    return segments


def latest_complete_day(daily: pd.DataFrame) -> dict | None:
    complete = daily[daily["complete"]]
    if complete.empty:
        return None
    row = complete.iloc[-1]
    return {"date": str(row["date"]), "mean": round(float(row["mean"]), 2), "hours": int(row["hours"])}


def month_baseline(daily: pd.DataFrame, date_text: str) -> dict | None:
    complete = daily[daily["complete"]].copy()
    if complete.empty:
        return None
    complete["month"] = pd.to_datetime(complete["date"]).dt.month
    month = pd.Timestamp(date_text).month
    same = complete[complete["month"] == month]
    if len(same) < 8:
        return None
    return {
        "month": month,
        "n_days": int(len(same)),
        "median_daily_mean": round(float(same["mean"].median()), 2),
    }


def build_station(meta: dict) -> dict | None:
    location_id = meta["location_id"]
    try:
        raw = load_location_raw(RAW_DIR, location_id)
    except FileNotFoundError:
        return None
    clean, audit = clean_measurements(raw)
    if clean.empty:
        return None
    segments = coordinate_segments(clean)
    latest = segments[-1] if segments else {
        "name": str(clean["location"].iloc[-1]),
        "latitude": float(clean["lat"].iloc[-1]),
        "longitude": float(clean["lon"].iloc[-1]),
    }
    place = assign_place(meta["explorer_name"] or latest["name"], latest["latitude"], latest["longitude"])
    if meta.get("locality") and meta["locality"] not in {"", "N/A"}:
        place = {
            "place": meta["locality"],
            "place_method": "OpenAQ Explorer locality",
            "place_distance_km": None,
        }

    parameters = sorted(p for p in clean["parameter"].dropna().unique() if p in {"pm1", "pm25", "pm10"})
    pm25_hourly = to_hourly(clean, "pm25")
    pm25_daily = daily_from_hourly(pm25_hourly)
    summary = series_summary(pm25_hourly, pm25_daily)
    latest_day = latest_complete_day(pm25_daily)
    health = classify_daily_pm25(latest_day["mean"]) if latest_day else None
    baseline = month_baseline(pm25_daily, latest_day["date"]) if latest_day else None
    unusual = None
    if latest_day and baseline:
        unusual = {
            "latest_minus_month_median": round(latest_day["mean"] - baseline["median_daily_mean"], 2),
            "month_median": baseline["median_daily_mean"],
            "month_days": baseline["n_days"],
        }

    hour_profile = hour_of_day_profile(pm25_hourly) if len(pm25_hourly) else []
    months = month_profile(pm25_daily) if len(pm25_daily) else []
    seasons = season_profile(pm25_daily) if len(pm25_daily) else []

    pollutant_summaries = {}
    for parameter in parameters:
        hourly = to_hourly(clean, parameter)
        daily = daily_from_hourly(hourly)
        pollutant_summaries[parameter] = series_summary(hourly, daily)

    record = {
        **meta,
        "display_name": meta["explorer_name"] or latest["name"],
        "latest_archive_name": latest["name"],
        "latitude": latest["latitude"],
        "longitude": latest["longitude"],
        "place": place["place"],
        "place_method": place["place_method"],
        "place_distance_km": place["place_distance_km"],
        "moved": len(segments) > 1,
        "segments": segments,
        "source_files": int(raw["source_file_count"].iloc[0]),
        "audit": audit,
        "parameters_present": sorted(clean["parameter"].dropna().unique().tolist()),
        "pm25": summary,
        "pollutants": pollutant_summaries,
        "latest_complete_day": latest_day,
        "health_band": health,
        "month_comparison": unusual,
        "peak_hour": peak_hour(hour_profile) if hour_profile else None,
        "peak_month": peak_month(months) if months else None,
        "instrument_class": "reference" if meta["is_monitor"] else "low-cost sensor",
    }
    series = {
        "location_id": location_id,
        "display_name": record["display_name"],
        "place": record["place"],
        "daily": downsample_daily(pm25_daily),
        "hour_profile": hour_profile,
        "month_profile": months,
        "season_profile": seasons,
        "monthly": monthly_means(pm25_daily),
    }
    write_json(SERIES_DIR / f"{location_id}.json", series)
    if location_id == 8664:
        pm25_hourly.assign(datetime_local=lambda df: df["datetime_local"].astype(str)).to_csv(
            PROCESSED_DIR / "hourly_pm25_8664.csv", index=False
        )
    return record


def reference_overlap(stations: list[dict], series_lookup: dict[int, dict]) -> dict:
    cities = ["Lahore", "Karachi", "Islamabad"]
    daily_maps = {}
    for city, location_id in (("Lahore", 8664), ("Karachi", 8156), ("Islamabad", 8634)):
        daily_maps[city] = {
            row["date"]: row["mean"]
            for row in series_lookup[location_id]["daily"]
            if row["complete"]
        }
    overlap_dates = sorted(set.intersection(*(set(daily_maps[city]) for city in cities)))
    overlap = {
        "n_days": len(overlap_dates),
        "first": overlap_dates[0] if overlap_dates else None,
        "last": overlap_dates[-1] if overlap_dates else None,
        "cities": {},
    }
    for city, mapping in daily_maps.items():
        values = [mapping[day] for day in overlap_dates]
        overlap["cities"][city] = {
            "mean_of_daily_means": round(float(sum(values) / len(values)), 2) if values else None,
            "median_of_daily_means": round(float(pd.Series(values).median()), 2) if values else None,
        }
    return overlap


def place_patterns(stations: list[dict]) -> list[dict]:
    """Compare winter and monsoon medians for places with enough measured days.

    Low-cost and reference monitors are not mixed. A place is included only
    when at least one station has 30 complete days in both seasons.
    """
    rows = []
    by_place: dict[str, list[dict]] = {}
    for station in stations:
        by_place.setdefault(station["place"], []).append(station)
    for place, group in sorted(by_place.items()):
        usable = []
        for station in group:
            series_path = SERIES_DIR / f"{station['location_id']}.json"
            series = json.loads(series_path.read_text(encoding="utf-8"))
            seasons = {row["season"]: row for row in series["season_profile"]}
            winter = seasons.get("Winter (Dec-Feb)")
            monsoon = seasons.get("Monsoon (Jun-Sep)")
            if not winter or not monsoon:
                continue
            if winter["n_days"] < 30 or monsoon["n_days"] < 30:
                continue
            usable.append(
                {
                    "location_id": station["location_id"],
                    "name": station["display_name"],
                    "instrument_class": station["instrument_class"],
                    "winter_median": winter["median"],
                    "winter_days": winter["n_days"],
                    "monsoon_median": monsoon["median"],
                    "monsoon_days": monsoon["n_days"],
                    "winter_minus_monsoon": round(winter["median"] - monsoon["median"], 2),
                }
            )
        if usable:
            rows.append({"place": place, "stations": usable})
    return rows


def main() -> int:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
    SERIES_DIR.mkdir(parents=True, exist_ok=True)

    catalog = load_catalog()
    stations = []
    skipped = []
    for index, meta in enumerate(catalog, start=1):
        print(f"[{index}/{len(catalog)}] location {meta['location_id']}", flush=True)
        record = build_station(meta)
        if record is None or not record["pm25"]["hourly_rows"]:
            skipped.append(meta["location_id"])
            continue
        stations.append(record)

    stations.sort(key=lambda row: (row["place"], row["display_name"], row["location_id"]))
    series_lookup = {}
    for location_id in (8664, 8156, 8634, 8088):
        path = SERIES_DIR / f"{location_id}.json"
        if path.exists():
            series_lookup[location_id] = json.loads(path.read_text(encoding="utf-8"))

    print("Evaluating Lahore forecast...", flush=True)
    lahore_hourly = pd.read_csv(PROCESSED_DIR / "hourly_pm25_8664.csv")
    lahore_hourly["datetime_local"] = pd.to_datetime(lahore_hourly["datetime_local"])
    forecast = evaluate_forecast(lahore_hourly)

    lahore = next(item for item in stations if item["location_id"] == 8664)
    places = sorted({station["place"] for station in stations})
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    summary = {
        "app": "Lahore Air Quality Watch",
        "author": {
            "name": "Hafiz Haider Ali",
            "github": "Haider7800",
            "role": "BS AI student, AI Engineer",
        },
        "collected_at_utc_date": collected_at,
        "coverage": {
            "stations_with_pm25": len(stations),
            "places_with_monitors": len(places),
            "places": places,
            "skipped_location_ids": skipped,
            "note": "Only places with downloaded monitor measurements are shown. Cities, towns, and villages without a monitor in this archive are not given estimated readings.",
        },
        "source": {
            "primary": "OpenAQ public S3 archive",
            "archive_url": "https://registry.opendata.aws/openaq/",
            "docs_url": "https://docs.openaq.org/aws/about",
            "api_note": "OpenAQ API v3 returned HTTP 401 without an API key, so measurements were taken from the public archive instead.",
            "boundary_note": "Candidate coordinates were checked against a Pakistan outline. Five Karachi coastal stations sit just outside the geoBoundaries outline and were kept because the downloaded files name Karachi and the coordinates are on the Karachi coast.",
        },
        "rules": {
            "negative_and_sentinel_removed": True,
            "daily_mean_requires_hours": MIN_HOURS_FOR_DAILY_MEAN,
            "spike_threshold_ugm3": SPIKE_THRESHOLD_UGM3,
            "timezone": "Asia/Karachi",
            "who_24h_guideline_ugm3": 15,
            "who_note": "WHO 2021 24-hour PM2.5 guideline is 15 µg/m³, defined as the 99th percentile of daily means, about 3 to 4 exceedance days a year. It is not a limit that every day must meet.",
        },
        "lahore_reference": {
            "location_id": 8664,
            "summary": lahore["pm25"],
            "peak_hour": lahore["peak_hour"],
            "peak_month": lahore["peak_month"],
            "audit": lahore["audit"],
            "source_files": lahore["source_files"],
            "latest_complete_day": lahore["latest_complete_day"],
            "health_band": lahore["health_band"],
        },
        "reference_overlap": reference_overlap(stations, series_lookup),
        "forecast": {
            "primary_horizon_hours": forecast["primary_horizon_hours"],
            "primary_reason": forecast["primary_reason"],
            "spike_definition": forecast["spike_definition"],
            "day_ahead": {
                "selected_lambda": forecast["day_ahead"]["selected_lambda"],
                "split": forecast["day_ahead"]["split"],
                "test_metrics": forecast["day_ahead"]["test_metrics"],
                "spike_metrics": forecast["day_ahead"]["spike_metrics"],
            },
            "next_hour": {
                "selected_lambda": forecast["next_hour"]["selected_lambda"],
                "split": forecast["next_hour"]["split"],
                "test_metrics": forecast["next_hour"]["test_metrics"],
                "spike_metrics": forecast["next_hour"]["spike_metrics"],
            },
        },
        "place_patterns": place_patterns(stations),
    }

    charts = {
        "reference_daily": {
            REFERENCE_IDS[location_id]: series_lookup[location_id]["daily"]
            for location_id in series_lookup
        },
        "reference_monthly": {
            REFERENCE_IDS[location_id]: series_lookup[location_id]["monthly"]
            for location_id in series_lookup
        },
        "lahore_hour_profile": series_lookup[8664]["hour_profile"],
        "lahore_month_profile": series_lookup[8664]["month_profile"],
        "lahore_season_profile": series_lookup[8664]["season_profile"],
        "city_hour_profiles": {
            REFERENCE_IDS[location_id]: series_lookup[location_id]["hour_profile"]
            for location_id in (8664, 8156, 8634)
            if location_id in series_lookup
        },
        "city_season_profiles": {
            REFERENCE_IDS[location_id]: series_lookup[location_id]["season_profile"]
            for location_id in (8664, 8156, 8634)
            if location_id in series_lookup
        },
        "forecast_daily_trace": forecast["held_out_daily_trace"],
    }

    catalog_public = [
        {
            "location_id": station["location_id"],
            "display_name": station["display_name"],
            "place": station["place"],
            "place_method": station["place_method"],
            "latitude": station["latitude"],
            "longitude": station["longitude"],
            "provider": station["provider"],
            "owner": station["owner"],
            "license": station["license"],
            "instrument_class": station["instrument_class"],
            "explorer_url": station["explorer_url"],
            "moved": station["moved"],
            "pm25": station["pm25"],
            "latest_complete_day": station["latest_complete_day"],
            "health_band": station["health_band"],
            "month_comparison": station["month_comparison"],
            "peak_hour": station["peak_hour"],
            "peak_month": station["peak_month"],
            "parameters_present": station["parameters_present"],
            "pollutants": station["pollutants"],
            "source_files": station["source_files"],
            "audit": station["audit"],
            "segments": station["segments"],
        }
        for station in stations
    ]

    write_json_pretty(PUBLIC_DATA / "summary.json", summary)
    write_json(PUBLIC_DATA / "charts.json", charts)
    write_json(PUBLIC_DATA / "locations.json", catalog_public)
    write_json_pretty(
        PUBLIC_DATA / "forecast.json",
        {k: v for k, v in forecast.items() if k not in {"held_out_daily_trace", "next_hour_daily_trace"}},
    )
    write_json_pretty(PROCESSED_DIR / "build_audit.json", {
        "stations": len(stations),
        "places": places,
        "skipped": skipped,
        "forecast_day_ahead": summary["forecast"]["day_ahead"]["test_metrics"],
    })
    print(f"Wrote {len(stations)} stations across {len(places)} places")
    print("day-ahead", json.dumps(summary["forecast"]["day_ahead"]["test_metrics"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
