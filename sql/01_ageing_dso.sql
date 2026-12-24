-- P61 (SAMPLE): ageing buckets + DSO, recomputed in pure SQL.
-- Bucket = days past due date at 2026-12-24, on outstanding balance only.
SELECT ageing_bucket,
       COUNT(*) AS open_invoices,
       SUM(outstanding_pkr) AS outstanding_pkr
FROM invoice_balances
WHERE outstanding_pkr > 0
GROUP BY ageing_bucket;

-- Headlines + DSO. DSO = (outstanding / credit sales in period) x days.
-- Period: 2026-01-01..2026-12-24 (358 days). Trailing-90 DSO uses sales
-- invoiced 2026-09-26..2026-12-24 (90 days) against total outstanding.
SELECT
    (SELECT SUM(amount_pkr) FROM invoices) AS billed_pkr,
    (SELECT SUM(amount_pkr) FROM payments) AS collected_pkr,
    (SELECT SUM(outstanding_pkr) FROM invoice_balances) AS outstanding_pkr,
    (SELECT SUM(outstanding_pkr) FROM invoice_balances
      WHERE ageing_bucket <> 'Current' AND outstanding_pkr > 0)
        AS overdue_pkr,
    ROUND(1.0 * (SELECT SUM(outstanding_pkr) FROM invoice_balances)
          / (SELECT SUM(amount_pkr) FROM invoices) * 358, 2) AS dso_period,
    ROUND(1.0 * (SELECT SUM(outstanding_pkr) FROM invoice_balances)
          / (SELECT SUM(amount_pkr) FROM invoices
              WHERE invoice_date >= '2026-09-26') * 90, 2) AS dso_trailing_90;
