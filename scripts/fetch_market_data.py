#!/usr/bin/env python3
"""Append Agmarknet mandi prices to the static site's local JSON history."""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "site" / "config.js"
MARKET_DIR = ROOT / "site" / "data" / "market"
PRICES_PATH = MARKET_DIR / "prices.json"
LATEST_PATH = MARKET_DIR / "latest.json"
METADATA_PATH = MARKET_DIR / "metadata.json"
API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
PAGE_SIZE = 1000
REQUEST_TIMEOUT = 30

SAMPLE_RECORDS = [
    {"commodity": "Paddy", "variety": "Common", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-08-15", "min_price": 1900, "max_price": 2200, "modal_price": 2050},
    {"commodity": "Paddy", "variety": "Common", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-09-15", "min_price": 1950, "max_price": 2250, "modal_price": 2100},
    {"commodity": "Paddy", "variety": "Common", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-10-15", "min_price": 2000, "max_price": 2300, "modal_price": 2200},
    {"commodity": "Paddy", "variety": "Common", "market": "Ranchi", "district": "Ranchi", "state": "Jharkhand", "date": "2025-08-15", "min_price": 1880, "max_price": 2180, "modal_price": 2020},
    {"commodity": "Paddy", "variety": "Common", "market": "Ranchi", "district": "Ranchi", "state": "Jharkhand", "date": "2025-09-15", "min_price": 1920, "max_price": 2220, "modal_price": 2080},
    {"commodity": "Paddy", "variety": "Common", "market": "Ranchi", "district": "Ranchi", "state": "Jharkhand", "date": "2025-10-15", "min_price": 1980, "max_price": 2280, "modal_price": 2160},
    {"commodity": "Maize", "variety": "Local", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-08-15", "min_price": 1700, "max_price": 1950, "modal_price": 1825},
    {"commodity": "Maize", "variety": "Local", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-09-15", "min_price": 1750, "max_price": 2000, "modal_price": 1875},
    {"commodity": "Maize", "variety": "Local", "market": "Gumla", "district": "Gumla", "state": "Jharkhand", "date": "2025-10-15", "min_price": 1800, "max_price": 2050, "modal_price": 1925},
    {"commodity": "Mustard", "variety": "Local", "market": "Lohardaga", "district": "Lohardaga", "state": "Jharkhand", "date": "2025-11-15", "min_price": 5200, "max_price": 5800, "modal_price": 5500},
    {"commodity": "Mustard", "variety": "Local", "market": "Lohardaga", "district": "Lohardaga", "state": "Jharkhand", "date": "2025-12-15", "min_price": 5300, "max_price": 5900, "modal_price": 5600},
]

FIELD_ALIASES = {
    "commodity": ("commodity",),
    "variety": ("variety",),
    "market": ("market",),
    "district": ("district",),
    "state": ("state",),
    "date": ("arrival_date", "date"),
    "min_price": ("min_price", "min price"),
    "max_price": ("max_price", "max price"),
    "modal_price": ("modal_price", "modal price"),
}


def load_market_areas(config_path=CONFIG_PATH):
    source = Path(config_path).read_text(encoding="utf-8")
    match = re.search(r'"marketAreas"\s*:\s*(\[[\s\S]*?\])\s*,', source)
    if not match:
        raise ValueError("site/config.js must define a JSON-compatible marketAreas array")
    markets = json.loads(match.group(1))
    if not isinstance(markets, list) or not markets:
        raise ValueError("marketAreas in site/config.js must not be empty")
    return markets


def read_dotenv(path=ROOT / ".env"):
    values = {}
    path = Path(path)
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip("\"'")
        values[key.strip()] = value
    return values


def api_key_from_environment():
    return os.environ.get("DATA_GOV_IN_API_KEY") or read_dotenv().get("DATA_GOV_IN_API_KEY")


def _record_value(record, aliases):
    normalized = {str(key).strip().casefold(): value for key, value in record.items()}
    for alias in aliases:
        value = normalized.get(alias.casefold())
        if value is not None:
            return value
    return None


def _parse_date(value):
    raw = str(value or "").strip()
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y"):
        try:
            return datetime.strptime(raw, pattern).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError("Unsupported mandi arrival date: {!r}".format(raw))


def _parse_price(value):
    raw = str(value or "").strip().replace(",", "")
    if not raw:
        raise ValueError("Mandi price is empty")
    number = float(raw)
    if number < 0:
        raise ValueError("Mandi price cannot be negative")
    return int(number) if number.is_integer() else number


def normalize_api_record(record):
    normalized = {}
    for field, aliases in FIELD_ALIASES.items():
        value = _record_value(record, aliases)
        if field in ("min_price", "max_price", "modal_price"):
            normalized[field] = _parse_price(value)
        elif field == "date":
            normalized[field] = _parse_date(value)
        else:
            normalized[field] = str(value or "").strip()
    if not normalized["commodity"] or not normalized["market"] or not normalized["district"]:
        raise ValueError("Agmarknet record is missing commodity, market, or district")
    return normalized


def fetch_district_records(api_key, market_areas, opener=urlopen):
    records = []
    for area in market_areas:
        offset = 0
        while True:
            query = {
                "api-key": api_key,
                "format": "json",
                "limit": PAGE_SIZE,
                "offset": offset,
                "filters[State]": area["state"],
                "filters[District]": area["district"],
            }
            request = Request(
                API_URL + "?" + urlencode(query),
                headers={"User-Agent": "Gumla Jal-Krishi Atlas market data fetcher/1.0"},
            )
            try:
                with opener(request, timeout=REQUEST_TIMEOUT) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                raise RuntimeError(
                    "data.gov.in returned HTTP {}. Check the API key and dataset access.".format(error.code)
                ) from None
            except URLError as error:
                raise RuntimeError("Could not reach data.gov.in: {}".format(error.reason)) from None
            batch = payload.get("records") or []
            records.extend(normalize_api_record(item) for item in batch)
            total = payload.get("total")
            offset += len(batch)
            if not batch or (total is not None and offset >= int(total)):
                break
    return records


def record_key(record):
    return tuple(str(record.get(field) or "").casefold() for field in ("commodity", "variety", "market", "date"))


def merge_records(existing, incoming):
    merged = {}
    for record in list(existing) + list(incoming):
        merged[record_key(record)] = record
    return sorted(
        merged.values(),
        key=lambda record: (
            record["date"],
            record["commodity"].casefold(),
            record["market"].casefold(),
            record["variety"].casefold(),
        ),
    )


def latest_records(records):
    latest = {}
    for record in records:
        key = (record["commodity"].casefold(), record["market"].casefold())
        previous = latest.get(key)
        if previous is None or (record["date"], record["variety"].casefold()) > (
            previous["date"], previous["variety"].casefold()
        ):
            latest[key] = record
    return sorted(
        latest.values(),
        key=lambda record: (record["commodity"].casefold(), record["market"].casefold()),
    )


def _load_existing(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("{} must contain a JSON array".format(path))
    return data


def _write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def update_market_files(
    incoming_records,
    sample_mode,
    prices_path=PRICES_PATH,
    latest_path=LATEST_PATH,
    metadata_path=METADATA_PATH,
):
    existing = _load_existing(prices_path)
    metadata_path = Path(metadata_path)
    existing_is_sample = False
    if metadata_path.exists():
        with metadata_path.open(encoding="utf-8") as file:
            existing_is_sample = bool(json.load(file).get("sample"))
    sample_data = False
    if sample_mode:
        if existing:
            sample_data = existing_is_sample
        else:
            existing = SAMPLE_RECORDS
            sample_data = True
    elif existing_is_sample:
        existing = []
    combined = merge_records(existing, incoming_records)
    _write_json(prices_path, combined)
    _write_json(latest_path, latest_records(combined))
    _write_json(metadata_path, {
        "sample": sample_data,
        "source": "Sample illustration" if sample_data else "data.gov.in Agmarknet",
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "record_count": len(combined),
    })
    return combined


def main():
    api_key = api_key_from_environment()
    market_areas = load_market_areas()
    if api_key:
        fetched = fetch_district_records(api_key, market_areas)
        records = update_market_files(fetched, sample_mode=False)
        print("Saved {} unique mandi price records.".format(len(records)))
    else:
        records = update_market_files([], sample_mode=True)
        print(
            "DATA_GOV_IN_API_KEY is not set; wrote {} clearly marked sample records. "
            "See README.md to create a key.".format(len(records))
        )


if __name__ == "__main__":
    main()
