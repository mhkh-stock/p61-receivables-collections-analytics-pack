# P61 Documentation (SAMPLE)

## What this pack is
A receivables and collections analysis for a fictional Pakistani FMCG
wholesaler (Potohar Wholesale Distribution, Rawalpindi): 120 customers,
2,266 invoices, 2,619 payments, Jan–Dec 2026, as of 24 Dec 2026,
synthetic data (seed 61). It demonstrates the method a client would
receive on their own invoice/payment extracts.

## Pipeline
`python src/run_all.py` runs, in order: generate_data (seeded SAMPLE
CSVs) → metrics (SQLite DB from sql/00_schema.sql, ageing, DSO,
collectors, segments, monthly, forecast, summary JSON + CSVs) →
data_quality (24 rules as code) → charts (4 PNG) → build_workbook
(live-formula xlsx) → build_report (PDF) → checks (independent
verification; count recorded in the summary, workbook/report rebuilt,
checks re-run).

## Key outputs
- outputs/receivables_summary_SAMPLE.json — headline numbers
- outputs/ageing_buckets_SAMPLE.csv, customer_balances_SAMPLE.csv,
  collector_effectiveness_SAMPLE.csv, payment_segments_SAMPLE.csv,
  monthly_billed_collected_SAMPLE.csv, cash_forecast_SAMPLE.csv,
  top_debtors_SAMPLE.csv, data_quality_SAMPLE.csv
- outputs/receivables_workbook_SAMPLE.xlsx — Dashboard (live
  formulas), Ageing, Customers, Collectors, Segments, Monthly,
  Forecast (live expected-collection formulas), Data quality,
  Notes & definitions
- outputs/receivables_report_SAMPLE.pdf + 4 chart PNGs (ageing,
  monthly billed vs collected, segments, cash-at-risk forecast)

## Definitions
See docs/method.md (ageing, DSO, segments, forecast assumptions and
sensitivity) and docs/data_dictionary.md (every raw column). Package
tiers: PACKAGE-NOTE.md. Data provenance: data/README.md.

## Honesty
SAMPLE synthetic data, fictional company, planted patterns stated in
README.md. Never real client work. Forecast recovery rates are stated
assumptions, not guarantees.
