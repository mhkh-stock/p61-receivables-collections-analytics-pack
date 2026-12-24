# P61 Method (SAMPLE)

## Ageing
Bucket = days past **due date** at the as-of date (24 Dec 2026),
applied to the **outstanding balance only** (invoice amount minus
payments received by the as-of date). A part-paid invoice ages only on
what remains; a fully paid invoice is in no bucket. Buckets: Current
(days overdue ≤ 0, i.e. not yet due), 1–30, 31–60, 61–90, 90+ (>90).
Bucket amounts sum exactly to total outstanding — checked three ways.
Ageing by invoice date instead of due date, or on full invoice amount,
are the two classic errors this definition avoids; both would flatter
or inflate overdue depending on terms mix.

## DSO (Days Sales Outstanding)
DSO = (outstanding receivables ÷ credit sales in period) × days in
period. Two variants are reported: **period DSO** (credit sales
1 Jan–24 Dec 2026, 358 days) and **trailing-90 DSO** (sales invoiced
26 Sep–24 Dec 2026, 90 days, against total outstanding). Trailing-90
reacts faster to recent sales/collection changes; period DSO is the
stable headline. Cash sales are excluded (this is a credit-sales
ledger); including them would understate DSO. DSO is an average — it
hides the bucket mix, which is why ageing is reported alongside.

## Collector effectiveness
Per collector (territory): invoices, billed, collected, collection
rate (collected ÷ billed), outstanding, overdue, overdue share of
outstanding, fully-paid invoice share. **Not adjusted for territory or
customer mix** — a collector inheriting chronic payers looks worse
through no fault of their own. Use it to target support and audit,
not as a standalone performance verdict.

## Payment-behaviour segments
Per customer: amount-weighted average days late across payments
received (on-time payments count 0 days late), overdue outstanding as
a share of billed, plus on-time share of billed reported alongside.
Segments: **Prompt** (avg late ≤3 days and overdue ≤5% of billed),
**Reliable** (≤15 days and ≤15%), **Slow** (≤40 days), else
**Chronic / at-risk**. Thresholds are stated conventions, agreed with
the client in a real engagement; moving them re-labels borderline
customers but never changes money totals.

## Cash-at-risk forecast
Expected collections = Σ bucket outstanding × cumulative recovery
assumption for the horizon. Assumptions (within 30/60/90 days):
Current 92/97/99%, 1–30 78/90/95%, 31–60 58/76/86%, 61–90 38/56/68%,
90+ 18/30/42%. Cash at risk after 90 days = outstanding − expected
90-day collections. These rates are **planning assumptions, not
estimates fitted to this data and not a guarantee**; in a real
engagement they would be calibrated on the client's own bucket
roll-rate history and agreed before use. Sensitivity: ±10 percentage
points on every 90-day rate moves expected 90-day collections by
±10% of outstanding. The forecast also assumes no new sales, no
write-offs and no disputes during the horizon.

## What is not modelled
Write-offs/bad-debt provisions, credit notes and returns,
early-payment discounts, disputed invoices, post-dated cheques and
dishonours, interest/late fees, and related-party balances. Each
changes ageing or DSO if present; treatments must be agreed first.

## Verification
Headlines are recomputed by pandas, by the SQL in `sql/` against the
SQLite DB, and by an independent dict-loop in `src/checks.py`
(including every customer/collector/month row and hand-computed
variant inputs). Data-quality rules run as code over every raw row.
