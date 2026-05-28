#!/usr/bin/env python3
"""Normalize foreclosure CSV records into clean JSON.

This starter script intentionally avoids scraping, database connections, secrets,
and production integrations. It reads a local CSV file, validates required fields,
normalizes common value formats, and writes review-ready JSON.
"""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

DEFAULT_LISTING_TYPE = "Foreclosure / Auction Opportunity"

FIELD_NAMES = [
    "source_name",
    "source_url",
    "county",
    "state",
    "document_type",
    "trustee_sale_number",
    "apn",
    "property_address",
    "city",
    "zip",
    "sale_date",
    "sale_time",
    "sale_location",
    "status_text",
    "suggested_listing_type",
    "suggested_category",
    "created_at",
    "raw_record_notes",
]

REQUIRED_FIELDS = [
    "source_name",
    "source_url",
    "county",
    "state",
    "document_type",
    "property_address",
    "city",
    "zip",
    "sale_date",
    "status_text",
    "suggested_listing_type",
    "suggested_category",
    "created_at",
]

DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"]
TIME_FORMATS = ["%H:%M", "%I:%M %p", "%I:%M%p", "%H:%M:%S"]


def clean_text(value: object) -> str:
    """Return a stripped string for CSV values, using empty text for nulls."""
    if value is None:
        return ""
    return str(value).strip()


def normalize_date(value: str) -> str:
    """Normalize known date formats to YYYY-MM-DD, otherwise return input."""
    cleaned = clean_text(value)
    if not cleaned:
        return ""

    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, date_format).date().isoformat()
        except ValueError:
            continue
    return cleaned


def normalize_time(value: str) -> str:
    """Normalize known time formats to 24-hour HH:MM, otherwise return input."""
    cleaned = clean_text(value).upper()
    if not cleaned:
        return ""

    for time_format in TIME_FORMATS:
        try:
            return datetime.strptime(cleaned, time_format).strftime("%H:%M")
        except ValueError:
            continue
    return cleaned


def normalize_zip(value: str) -> str:
    """Normalize short numeric ZIP values to five digits."""
    cleaned = clean_text(value)
    if cleaned.isdigit() and len(cleaned) < 5:
        return cleaned.zfill(5)
    return cleaned


def normalize_created_at(value: str) -> str:
    """Normalize a timestamp to UTC ISO-8601 text when possible."""
    cleaned = clean_text(value)
    if not cleaned:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    parseable = cleaned.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(parseable)
    except ValueError:
        return cleaned

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_record(row: Dict[str, object]) -> Dict[str, str]:
    """Map a CSV row onto the normalized foreclosure record shape."""
    record = {field: clean_text(row.get(field, "")) for field in FIELD_NAMES}
    record["state"] = record["state"].upper()
    record["zip"] = normalize_zip(record["zip"])
    record["sale_date"] = normalize_date(record["sale_date"])
    record["sale_time"] = normalize_time(record["sale_time"])
    record["created_at"] = normalize_created_at(record["created_at"])

    if not record["suggested_listing_type"]:
        record["suggested_listing_type"] = DEFAULT_LISTING_TYPE

    return record


def missing_required_fields(record: Dict[str, str]) -> List[str]:
    """Return required field names whose normalized values are empty."""
    return [field for field in REQUIRED_FIELDS if not record.get(field)]


def import_records(rows: Iterable[Dict[str, object]]) -> Tuple[List[Dict[str, str]], int, List[str]]:
    """Normalize rows and return valid records, missing count, and warnings."""
    clean_records: List[Dict[str, str]] = []
    missing_count = 0
    warnings: List[str] = []

    for row_number, row in enumerate(rows, start=2):
        record = normalize_record(row)
        missing = missing_required_fields(record)
        if missing:
            missing_count += 1
            warnings.append(f"Row {row_number} skipped; missing required fields: {', '.join(missing)}")
            continue
        clean_records.append(record)

    return clean_records, missing_count, warnings


def read_csv(input_path: Path) -> List[Dict[str, object]]:
    """Read foreclosure rows from a local CSV file."""
    with input_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return list(reader)


def write_json(output_path: Path, records: List[Dict[str, str]]) -> None:
    """Write normalized foreclosure rows to a local JSON file."""
    with output_path.open("w", encoding="utf-8") as json_file:
        json.dump(records, json_file, indent=2, ensure_ascii=False)
        json_file.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Normalize foreclosure CSV records into clean JSON.")
    parser.add_argument("input_csv", type=Path, help="Path to source CSV file")
    parser.add_argument("output_json", type=Path, help="Path where clean JSON should be written")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    rows = read_csv(args.input_csv)
    records, missing_count, warnings = import_records(rows)
    write_json(args.output_json, records)

    for warning in warnings:
        print(warning)

    print(f"Total records imported: {len(records)}")
    print(f"Records missing required fields: {missing_count}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
