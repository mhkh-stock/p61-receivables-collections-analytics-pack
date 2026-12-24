# P61 Data (SAMPLE)

Everything here is SAMPLE data for the fictional Potohar Wholesale
Distribution, Rawalpindi. Never real client data.

- `raw/customers_SAMPLE.csv` — 120 SAMPLE wholesale customers across
  Rawalpindi, Islamabad, Attock, Jhelum and Chakwal, each with a
  collector, credit terms (15/30/45 days) and a credit limit.
- `raw/invoices_SAMPLE.csv` — 2,266 SAMPLE credit-sale invoices,
  1 Jan–20 Dec 2026, due date = invoice date + terms.
- `raw/payments_SAMPLE.csv` — 2,619 SAMPLE payments allocated to
  invoices (part-payments and instalments included), received on or
  before the as-of date 24 Dec 2026.
- `processed/potohar_SAMPLE.db` — SQLite database rebuilt by
  `python src/run_all.py` from `sql/00_schema.sql`; rebuildable and
  not shipped.

Generation is deterministic: `src/generate_data.py`, seed 61, with
planted patterns stated in the project README (chronic late-payer
minority, weaker Jhelum/Chakwal collections, December sales peak).
Customer names are region/type labels suffixed (SAMPLE), not real
businesses.
