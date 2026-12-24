#!/usr/bin/env python3
"""Download OpenAQ public S3 archive files for Pakistani stations.

The OpenAQ v3 API requires an API key. This script uses the public archive:
https://registry.opendata.aws/openaq/
https://docs.openaq.org/aws/about
"""

from __future__ import annotations

import argparse
import csv
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "openaq"
CATALOG = ROOT / "data" / "processed" / "pakistan_s3_locations.csv"
S3_BASE = "https://openaq-data-archive.s3.amazonaws.com"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
USER_AGENT = "LahoreAirQualityWatch/1.0 (research portfolio; OpenAQ S3 download)"


def fetch(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def list_keys(location_id: int) -> list[str]:
    keys: list[str] = []
    token: str | None = None
    prefix = f"records/csv.gz/locationid={location_id}/"
    while True:
        query = {
            "list-type": "2",
            "prefix": prefix,
            "max-keys": "1000",
        }
        if token:
            query["continuation-token"] = token
        url = f"{S3_BASE}/?{urllib.parse.urlencode(query)}"
        root = ET.fromstring(fetch(url))
        for contents in root.findall("s3:Contents", NS):
            key = contents.find("s3:Key", NS)
            if key is not None and key.text and key.text.endswith(".csv.gz"):
                keys.append(key.text)
        truncated = root.find("s3:IsTruncated", NS)
        if truncated is not None and truncated.text == "true":
            next_token = root.find("s3:NextContinuationToken", NS)
            token = next_token.text if next_token is not None else None
            if not token:
                break
        else:
            break
    return sorted(keys)


def download_key(key: str) -> tuple[str, str]:
    dest = RAW_DIR / key
    if dest.exists() and dest.stat().st_size > 0:
        return key, "cached"
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = f"{S3_BASE}/{key}"
    try:
        payload = fetch(url)
    except urllib.error.HTTPError as exc:
        return key, f"http-{exc.code}"
    except Exception as exc:  # noqa: BLE001 - download script reports and continues
        return key, f"error-{type(exc).__name__}"
    if not payload.startswith(b"\x1f\x8b"):
        return key, "not-gzip"
    dest.write_bytes(payload)
    return key, "downloaded"


def catalog_ids() -> list[int]:
    if not CATALOG.exists():
        raise FileNotFoundError(f"Missing {CATALOG}. Run scripts/discover_pakistan.py first.")
    ids = []
    with CATALOG.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            ids.append(int(row["location_id"]))
    return ids


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--location-id", type=int, action="append")
    args = parser.parse_args()

    location_ids = args.location_id or catalog_ids()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    total_ok = 0
    total_fail = 0

    for location_id in location_ids:
        print(f"Listing location {location_id}...", flush=True)
        keys = list_keys(location_id)
        print(f"  {len(keys)} daily files", flush=True)
        ok = 0
        fail = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(download_key, key) for key in keys]
            for i, future in enumerate(as_completed(futures), start=1):
                key, status = future.result()
                if status in {"cached", "downloaded"}:
                    ok += 1
                else:
                    fail += 1
                    print(f"  FAIL {key}: {status}", flush=True)
                if i % 400 == 0 or i == len(keys):
                    print(f"  {i}/{len(keys)}", flush=True)
        print(f"  done ok={ok} fail={fail}", flush=True)
        total_ok += ok
        total_fail += fail

    print(f"Finished. ok={total_ok} fail={total_fail}")
    return 1 if total_fail else 0


if __name__ == "__main__":
    sys.exit(main())
