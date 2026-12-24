#!/usr/bin/env python3
"""Discover OpenAQ archive locations whose coordinates fall inside Pakistan.

The OpenAQ v3 API needs a key. This script lists every location prefix in the
public S3 archive, downloads a small sample file, and keeps a location when a
sample coordinate falls inside data/reference/pakistan.geojson, or when the
file names Karachi and the coordinate is on the Karachi coast.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S3_BASE = "https://openaq-data-archive.s3.amazonaws.com"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
UA = "LahoreAirQualityWatch/1.0 (Pakistan station discovery)"
BOUNDARY = ROOT / "data" / "reference" / "pakistan.geojson"
OUT = ROOT / "data" / "processed" / "pakistan_s3_locations.csv"


def fetch(url: str, timeout: int = 45) -> bytes:
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(0.4 * (attempt + 1))
    raise last_error  # type: ignore[misc]


def load_rings() -> list[list[list[float]]]:
    feature = json.loads(BOUNDARY.read_text(encoding="utf-8"))
    geom = feature["geometry"]
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]


def point_in_ring(lon: float, lat: float, ring: list[list[float]]) -> bool:
    inside = False
    j = len(ring) - 1
    for i, point in enumerate(ring):
        xi, yi = point[0], point[1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-18) + xi:
            inside = not inside
        j = i
    return inside


def in_pakistan(lat: float, lon: float, rings: list[list[list[float]]]) -> bool:
    return any(point_in_ring(lon, lat, ring) for ring in rings)


def list_location_ids() -> list[str]:
    ids: list[str] = []
    token: str | None = None
    while True:
        query = {
            "list-type": "2",
            "prefix": "records/csv.gz/locationid=",
            "delimiter": "/",
            "max-keys": "1000",
        }
        if token:
            query["continuation-token"] = token
        root = ET.fromstring(fetch(f"{S3_BASE}/?{urllib.parse.urlencode(query)}", timeout=90))
        for prefix in root.findall("s3:CommonPrefixes", NS):
            text = prefix.find("s3:Prefix", NS)
            if text is None or not text.text:
                continue
            ids.append(text.text.split("locationid=")[1].strip("/"))
        truncated = root.find("s3:IsTruncated", NS)
        if truncated is not None and truncated.text == "true":
            next_token = root.find("s3:NextContinuationToken", NS)
            token = next_token.text if next_token is not None else None
            if not token:
                break
        else:
            break
    return ids


def list_keys(location_id: str, max_keys: int = 8) -> list[str]:
    query = {
        "list-type": "2",
        "prefix": f"records/csv.gz/locationid={location_id}/",
        "max-keys": str(max_keys),
    }
    root = ET.fromstring(fetch(f"{S3_BASE}/?{urllib.parse.urlencode(query)}"))
    keys = []
    for contents in root.findall("s3:Contents", NS):
        key = contents.find("s3:Key", NS)
        if key is not None and key.text:
            keys.append(key.text)
    return keys


def coords_from_key(key: str) -> tuple[str, float, float] | None:
    payload = fetch(f"{S3_BASE}/{key}")
    with gzip.open(io.BytesIO(payload), "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            lat_raw = (row.get("lat") or "").strip()
            lon_raw = (row.get("lon") or "").strip()
            if not lat_raw or not lon_raw:
                continue
            try:
                lat = float(lat_raw)
                lon = float(lon_raw)
            except ValueError:
                continue
            if lat == 0 and lon == 0:
                continue
            return row.get("location", ""), lat, lon
    return None


def sample_location(location_id: str, rings: list[list[list[float]]]) -> dict | None:
    keys = list_keys(location_id)
    if not keys:
        return None
    parsed = None
    for key in keys:
        parsed = coords_from_key(key)
        if parsed:
            break
    if not parsed:
        return None
    name, lat, lon = parsed
    karachi_coast = "karachi" in name.lower() and 24.7 <= lat <= 25.1 and 66.8 <= lon <= 67.3
    if not in_pakistan(lat, lon, rings) and not karachi_coast:
        return None
    return {
        "location_id": location_id,
        "archive_name": name,
        "latitude": lat,
        "longitude": lon,
    }


def main() -> int:
    rings = load_rings()
    ids = list_location_ids()
    print(f"archive locations: {len(ids)}", flush=True)
    found: list[dict] = []
    done = 0
    with ThreadPoolExecutor(max_workers=40) as pool:
        futures = {pool.submit(sample_location, location_id, rings): location_id for location_id in ids}
        for future in as_completed(futures):
            done += 1
            row = future.result()
            if row:
                found.append(row)
            if done % 1000 == 0 or done == len(ids):
                print(f"{done}/{len(ids)} pakistan={len(found)}", flush=True)
    found.sort(key=lambda row: int(row["location_id"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["location_id", "archive_name", "latitude", "longitude"])
        writer.writeheader()
        writer.writerows(found)
    print(f"wrote {len(found)} Pakistan locations to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
