-- P61 (SAMPLE): collector effectiveness + customer balances in SQL.
SELECT collector,
       COUNT(*) AS invoices,
       SUM(amount_pkr) AS billed_pkr,
       SUM(paid_pkr) AS collected_pkr,
       SUM(outstanding_pkr) AS outstanding_pkr,
       SUM(CASE WHEN ageing_bucket <> 'Current' AND outstanding_pkr > 0
                THEN outstanding_pkr ELSE 0 END) AS overdue_pkr,
       ROUND(100.0 * SUM(paid_pkr) / SUM(amount_pkr), 2)
           AS collection_rate_pct
FROM invoice_balances
GROUP BY collector
ORDER BY collection_rate_pct;

-- Customer balances with on-time share (paid on/before due date / billed).
SELECT c.customer_id, c.customer_name, c.region, c.collector,
       SUM(b.amount_pkr) AS billed_pkr,
       SUM(b.paid_pkr) AS paid_pkr,
       SUM(b.outstanding_pkr) AS outstanding_pkr,
       ROUND(100.0 * COALESCE((
           SELECT SUM(p.amount_pkr) FROM payments p
           JOIN invoices i2 ON i2.invoice_id = p.invoice_id
           WHERE p.customer_id = c.customer_id
             AND p.payment_date <= i2.due_date), 0)
           / SUM(b.amount_pkr), 2) AS on_time_share_pct
FROM customers c
JOIN invoice_balances b ON b.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY outstanding_pkr DESC;
