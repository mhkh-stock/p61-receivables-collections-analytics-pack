# P61 Data Dictionary (SAMPLE)

All data is synthetic (seed 61) for the fictional Potohar Wholesale
Distribution, Rawalpindi. Amounts are PKR, whole rupees.

## data/raw/customers_SAMPLE.csv (120 rows)
| Column | Meaning |
|---|---|
| customer_id | CUST-001…CUST-120 (SAMPLE id) |
| customer_name | Region + type + number, suffixed (SAMPLE) |
| customer_type | General Store / Supermarket / Pharmacy / Hotel / Cafe / Institutional |
| region | Rawalpindi / Islamabad / Attock / Jhelum / Chakwal |
| collector | Assigned collector (SAMPLE), one per region |
| terms_days | Credit terms: 15, 30 or 45 days |
| credit_limit_pkr | Approved credit limit |
| opened_year | Year the (fictional) account opened |

## data/raw/invoices_SAMPLE.csv (2,266 rows)
| Column | Meaning |
|---|---|
| invoice_id | INV-00001… (SAMPLE id) |
| customer_id | Buyer, joins to customers |
| invoice_date | 2026-01-01…2026-12-20 |
| due_date | invoice_date + terms_days |
| terms_days | Terms applied to this invoice |
| amount_pkr | Invoiced (credit-sale) amount |
| collector / region | Copied from the customer at invoice time |

## data/raw/payments_SAMPLE.csv (2,619 rows)
| Column | Meaning |
|---|---|
| payment_id | PAY-00001… (SAMPLE id) |
| invoice_id | Invoice this payment is allocated to |
| customer_id | Payer, joins to customers |
| payment_date | Date received, ≤ as-of 2026-12-24 |
| amount_pkr | Amount received (part-payments allowed) |
| method | Bank transfer / Cash / Cheque / Mobile wallet |
| collector | Collector credited with the receipt |

## Derived (outputs + SQLite view `invoice_balances`)
paid_pkr (Σ payments per invoice), outstanding_pkr (amount − paid),
days_overdue (as-of − due_date), ageing_bucket (Current / 1–30 /
31–60 / 61–90 / 90+ / Paid), on_time_share_pct, avg_days_late
(amount-weighted, on-time = 0), segment (Prompt / Reliable / Slow /
Chronic / at-risk), credit_utilisation_pct (outstanding ÷ limit).
Definitions: docs/method.md.
