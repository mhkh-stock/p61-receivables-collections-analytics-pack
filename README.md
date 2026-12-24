# P61 — Receivables & Collections Analytics Pack: who owes what, how late, and how much cash is at risk

**Client (SAMPLE):** Potohar Wholesale Distribution, Rawalpindi —
fictional Pakistani FMCG wholesaler · **Data:** 120 customers, 2,266
invoices, 2,619 payments, Jan–Dec 2026, as of 24 Dec 2026 ·
**Status: SAMPLE delivery on DEMO data**
**Tools:** Python (pandas) · SQLite SQL · Excel live formulas ·
reportlab · matplotlib
**Deliverable:** receivables ageing (Current / 1–30 / 31–60 / 61–90 /
90+ days past due), DSO, collector effectiveness, customer
payment-behaviour segments, top-debtor concentration and an
assumption-based cash-at-risk forecast — as CSVs + summary JSON +
`outputs/receivables_workbook_SAMPLE.xlsx` (live-formula dashboard) +
`outputs/receivables_report_SAMPLE.pdf` + 4 charts + rerunnable
pipeline with an independent verification suite

> ⚠️ **What this is and is not.** Potohar Wholesale Distribution is a
> fictional company and every number comes from synthetic data
> (seed 61) with openly planted patterns: a chronic late-payer
> minority, weaker collections in the Jhelum/Chakwal territories and a
> December sales peak. This is never claimed as real client work. The
> cash forecast uses **stated recovery assumptions** per ageing bucket
> (see `docs/method.md`) — it is a planning estimate, not a fitted
> model and not a guarantee of collection.

Every headline is computed three ways — pandas, the SQL in `sql/` run
against the SQLite database, and a plain dict-loop recomputation in
`src/checks.py` — plus hand-computed variant inputs (ageing-bucket
boundaries, DSO, segment thresholds, forecast arithmetic).

## Business question it answers

> "How much are we owed, how much of it is overdue and by how long,
> which customers and collectors drive the problem — and how much cash
> can we reasonably expect in the next 30/60/90 days?"

## Findings (computed from the SAMPLE data)

- **Scale:** billed **PKR 422,823,000**, collected **PKR 339,398,100**
  (80.27%), outstanding **PKR 83,424,900** across 580 open invoices;
  1,686 of 2,266 invoices are fully paid.
- **Overdue:** **PKR 47,226,600** is past due — 56.61% of everything
  outstanding. The **90+ bucket alone is PKR 21,858,400 (26.20%)**;
  Current (not yet due) is PKR 36,198,300 (43.39%), 1–30 days
  PKR 14,874,800, 31–60 PKR 6,080,400, 61–90 PKR 4,413,000.
- **DSO 70.64 days** (period formula, 358 days) and **68.17 days**
  trailing-90 — against credit terms of only 15/30/45 days, so the
  business funds roughly an extra month of sales beyond its own terms.
- **Worst segment: Chronic / at-risk** — 18 of 120 customers collect
  at only **46.09%** of billed and hold PKR 30,393,400 (36.43%) of
  outstanding. Prompt payers (44 customers) collect at 89.88%.
- **Collectors:** Collector D (SAMPLE, Jhelum) is weakest at 74.78%
  collected with 80.07% of its outstanding overdue; Collector C
  (Attock) leads at 88.25%. Raw league tables need territory mix
  before they become performance judgements (see limits).
- **Concentration:** the top 10 debtors hold 34.53% of outstanding and
  19 customers are over their credit limit on outstanding balance.
- **Cash at risk:** under the stated recovery assumptions, expected
  collections are PKR 54,042,864 in 30 days, PKR 62,149,575 in 60 and
  **PKR 67,377,889 in 90**, leaving **PKR 16,047,011** at risk after
  90 days. Shifting every 90-day recovery rate by 10 points moves the
  90-day figure by about PKR 8,342,490 either way.

## Definitions that decide the numbers

Ageing bucket = days past **due date** at 24 Dec 2026 on the
**outstanding balance only** (part-paid invoices age on what remains):
Current ≤0, 1–30, 31–60, 61–90, 90+. DSO = (outstanding ÷ credit
sales) × days; period DSO uses 1 Jan–24 Dec 2026 (358 days),
trailing-90 uses sales invoiced in the last 90 days against total
outstanding. Behaviour segment from amount-weighted average days late
and overdue share of billed (Prompt ≤3 days & ≤5% overdue; Reliable
≤15 & ≤15%; Slow ≤40; else Chronic / at-risk); on-time share is
reported alongside. Forecast recovery assumptions (cumulative, within
30/60/90 days): Current 92/97/99%, 1–30 78/90/95%, 31–60 58/76/86%,
61–90 38/56/68%, 90+ 18/30/42%. Full definitions: `docs/method.md`.

## Structure

```
data/raw/       SAMPLE customers + invoices + payments CSVs
data/processed/ SQLite DB (rebuildable, not shipped)
sql/            00 schema+balance view, 01 ageing/DSO,
                02 collectors/segments, 03 forecast/concentration
src/            receivables_model, generate_data, metrics, data_quality,
                charts, build_workbook, build_report, checks, run_all
outputs/        summary JSON, CSVs, workbook, PDF report, 4 charts
docs/           data_dictionary.md, method.md
```

## How to rebuild

```bash
python src/run_all.py
```

Generates the SAMPLE data (seed 61), builds the SQLite database from
`sql/00_schema.sql`, computes ageing/DSO/collectors/segments/forecast,
runs data-quality rules, writes CSVs/JSON/charts/workbook/report, then
runs the verification suite.

## Honesty notes

- SAMPLE synthetic data, fictional company; never real client work.
- Forecast recovery rates are stated assumptions, not estimates fitted
  to payment history, and not a guarantee; sensitivity is reported.
- No write-offs, credit notes, early-payment discounts, disputed
  invoices or dishonoured cheques are modelled — a real engagement
  must agree those treatments before ageing is trusted.
- Collector comparisons are not adjusted for territory/customer mix;
  they flag where to look, not who to blame.
- DSO here uses invoiced credit sales only; cash sales (excluded)
  would change a blended DSO.
- Planted patterns are stated openly; finding them proves the method
  detects them, not that any real wholesaler has them.
