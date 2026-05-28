# Foreclosure Data Ingestion Starter

This starter module provides a safe, offline workflow for preparing public foreclosure records for future MLS for the Public listing review.

It does **not** scrape websites, connect to any production database, or use secrets/API keys. All examples are synthetic sample records.

## Files

- `schema.json` — normalized foreclosure listing schema and required fields.
- `sample_foreclosures.csv` — example source CSV with synthetic data.
- `sample_foreclosures.json` — example normalized JSON output.
- `ingest_foreclosures.py` — CSV ingestion script that validates, normalizes, and exports clean JSON.

## Normalized fields

Each clean record uses these fields:

- `source_name`
- `source_url`
- `county`
- `state`
- `document_type`
- `trustee_sale_number`
- `apn`
- `property_address`
- `city`
- `zip`
- `sale_date`
- `sale_time`
- `sale_location`
- `status_text`
- `suggested_listing_type`
- `suggested_category`
- `created_at`
- `raw_record_notes`

The default `suggested_listing_type` is:

```text
Foreclosure / Auction Opportunity
```

## Workflow

1. Collect public foreclosure records from an approved source manually or from a future approved integration.
2. Save records as CSV using the column names from `sample_foreclosures.csv`.
3. Run the ingestion script locally.
4. Review the generated clean JSON before any future import step.
5. Only after human review, connect a separate future importer to staging infrastructure. This starter intentionally does not include database connectivity.


## Clark County, Nevada template

Use `templates/clark-county-nv-template.csv` as an offline CSV starting point for synthetic Clark County, Nevada foreclosure review candidates. The template already uses the normalized `schema.json` field names and includes three sample rows for `Trustee Sale`, `Foreclosure`, and `Auction` categories.

To try it locally from this folder:

```bash
python3 ingest_foreclosures.py templates/clark-county-nv-template.csv clean_clark_county_nv_foreclosures.json
```

Replace the synthetic sample rows only with manually reviewed public-record details from approved sources. Do not add owner names, private data, scraped website content, credentials, or database connection details to this CSV.

## Required fields

The script requires these fields before a row can be exported:

- `source_name`
- `source_url`
- `county`
- `state`
- `document_type`
- `property_address`
- `city`
- `zip`
- `sale_date`
- `status_text`
- `suggested_listing_type`
- `suggested_category`
- `created_at`

Optional fields may be blank and are exported as empty strings.

## Run the sample import

From this folder:

```bash
python3 ingest_foreclosures.py sample_foreclosures.csv clean_foreclosures.json
```

Expected console output includes:

```text
Total records imported: 2
Records missing required fields: 0
```

## Normalization behavior

The script:

- trims whitespace from all values;
- normalizes `state` to uppercase two-letter text when provided that way;
- formats ZIP codes as five digits when the value is numeric and shorter than five digits;
- normalizes supported sale dates to `YYYY-MM-DD`;
- normalizes supported sale times to `HH:MM` in 24-hour time;
- fills a blank `suggested_listing_type` with `Foreclosure / Auction Opportunity` before validation;
- writes UTF-8 pretty-printed JSON.

## Safety notes

- Do not place real credentials, tokens, or private URLs in CSV files.
- Do not scrape court, trustee, or county websites with this starter.
- Do not import generated JSON directly into production.
- Treat all records as review candidates until verified against the authoritative public source.
