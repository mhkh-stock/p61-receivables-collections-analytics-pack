# P61 — Package Note (Fiverr-ready)

**Gig title:** I will build your receivables & collections pack — ageing buckets, DSO, collector effectiveness, payment-behaviour segments and a cash-at-risk forecast, verified three ways

**What the client gets:** from their customer, invoice and payment
extracts: an ageing report (Current / 1–30 / 31–60 / 61–90 / 90+ days
past due, on outstanding balance), DSO (period and trailing-90),
collector effectiveness, customer payment-behaviour segments
(Prompt / Reliable / Slow / Chronic), top-debtor concentration and
credit-limit breaches, monthly billed-vs-collected, and a 30/60/90-day
expected-collections forecast under recovery assumptions agreed with
the client — as a live-formula Excel workbook, a PDF report, tidy
CSVs, SQL that recomputes every headline, and a rerunnable pipeline
with a verification suite.

**Honest note (in the repo, stated plainly):** this is a sample
delivery on synthetic data — Potohar Wholesale Distribution, a
fictional Rawalpindi wholesaler, 120 customers and 2,266 invoices
(seed 61), planted patterns stated openly. The skill and method are
real, the business is not. The sample proves the method works:
PKR 83,424,900 outstanding reconciled to billed minus collected,
56.61% of it overdue, 90+ bucket PKR 21,858,400, DSO 70.64 days,
18 Chronic customers holding 36.43% of outstanding at a 46.09%
collection rate, and PKR 16,047,011 cash at risk after 90 days under
the stated recovery assumptions.

## Tiers (Hashir's band)

| Tier | Price | Delivery | Includes |
|---|---|---|---|
| Basic | $20 | 2 days | Ageing report + DSO + top-debtor list from the client's invoice/payment extract: tidy CSVs, definitions sheet, reconciliation check |
| Standard | $65 | 4 days | Everything in Basic + collector effectiveness, payment-behaviour segments, monthly billed-vs-collected, live-formula Excel workbook, PDF report + charts, SQL recomputation of headlines |
| Premium | $140 | 6 days | Everything in Standard + 30/60/90-day cash-at-risk forecast with sensitivity, data-quality rules as code, rerunnable pipeline + verification suite for refresh, and 1 revision round |

**What's NOT included:** chasing debtors or contacting the client's
customers; legal/recovery advice; credit scoring from external
bureaus; access to production accounting systems or credential
handling — work runs on an extract the client exports. The forecast is
an assumption-based planning estimate, never a collection guarantee.

**Delivery time note:** counts from the day the client shares the
customer/invoice/payment extracts and confirms the definitions that
decide the numbers — as-of date, ageing basis, write-off/credit-note
treatment, forecast recovery assumptions — not from order placement.

**Proof this service works:** this repo's SAMPLE — ageing buckets sum
exactly to outstanding, headlines recomputed independently by
dict-loop, SQL and pandas, every customer/collector/month row checked,
hand-computed variant inputs (bucket boundaries, DSO, segments,
forecast) checked, workbook formulas live, headline numbers in the
docs machine-checked against the computed summary, data-quality rules
as code over every raw row.
