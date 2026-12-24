#!/usr/bin/env python3
"""Read provider, owner, locality, and licence text from OpenAQ Explorer pages.

Explorer pages embed the location record in the HTML. This script does not use
the OpenAQ API, which requires a key.
"""

from __future__ import annotations

import csv
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "processed" / "pakistan_s3_locations.csv"
OUT = ROOT / "data" / "processed" / "explorer_metadata.csv"
UA = "LahoreAirQualityWatch/1.0 (OpenAQ Explorer metadata)"


def fetch(location_id: int) -> str:
    url = f"https://explore.openaq.org/locations/{location_id}"
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(0.5 * (attempt + 1))
    raise last_error  # type: ignore[misc]


def extract_object(html: str, location_id: int) -> dict:
    marker = f'id:{location_id},name:"'
    start = html.find(marker)
    if start < 0:
        raise ValueError(f"location object not found for {location_id}")
    # Walk back to the opening brace of this object.
    brace = html.rfind("{", 0, start)
    depth = 0
    end = None
    for index in range(brace, len(html)):
        char = html[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise ValueError(f"unterminated location object for {location_id}")
    raw = html[brace:end]
    # The payload is JavaScript, not JSON. Pull the fields we need with regex.
    def text_field(name: str) -> str:
        match = re.search(rf'{name}:"([^"]*)"', raw)
        return match.group(1) if match else ""

    def nested_name(name: str) -> str:
        match = re.search(rf'{name}:(?:\{{|\$R\[\d+\]=\{{)[^}}]*name:"([^"]*)"', raw)
        return match.group(1) if match else ""

    if "licenses:null" in raw:
        licenses = "null"
    else:
        start_lic = raw.find("licenses:")
        end_lic = raw.find("],bounds", start_lic)
        chunk = raw[start_lic:end_lic] if start_lic >= 0 and end_lic > start_lic else ""
        names = re.findall(r'id:\d+,name:"([^"]+)"', chunk)
        licenses = "; ".join(names)

    country = ""
    country_match = re.search(r'country:(?:\{|\$R\[\d+\]=\{)[^}]*code:"([^"]*)"', raw)
    if country_match:
        country = country_match.group(1)

    return {
        "location_id": location_id,
        "explorer_name": text_field("name"),
        "locality": text_field("locality"),
        "country": country,
        "provider": nested_name("provider"),
        "owner": nested_name("owner"),
        "is_monitor": "true" if "isMonitor:!0" in raw or "isMonitor:true" in raw else "false",
        "licenses_raw": licenses or "",
        "explorer_url": f"https://explore.openaq.org/locations/{location_id}",
    }


def one(location_id: int) -> dict:
    try:
        html = fetch(location_id)
        return extract_object(html, location_id)
    except Exception as exc:  # noqa: BLE001
        return {
            "location_id": location_id,
            "explorer_name": "",
            "locality": "",
            "country": "",
            "provider": "",
            "owner": "",
            "is_monitor": "",
            "licenses_raw": "",
            "explorer_url": f"https://explore.openaq.org/locations/{location_id}",
            "error": f"{type(exc).__name__}: {exc}",
        }


def main() -> int:
    ids = []
    with CATALOG.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            ids.append(int(row["location_id"]))
    rows = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(one, location_id) for location_id in ids]
        for i, future in enumerate(as_completed(futures), start=1):
            rows.append(future.result())
            if i % 50 == 0 or i == len(ids):
                print(f"{i}/{len(ids)}", flush=True)
    rows.sort(key=lambda row: int(row["location_id"]))
    fieldnames = [
        "location_id",
        "explorer_name",
        "locality",
        "country",
        "provider",
        "owner",
        "is_monitor",
        "licenses_raw",
        "explorer_url",
        "error",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})
    errors = sum(1 for row in rows if row.get("error"))
    print(f"wrote {OUT} errors={errors}")
    # Explorer 404s are recorded on the row. The CSV is still the metadata source.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
