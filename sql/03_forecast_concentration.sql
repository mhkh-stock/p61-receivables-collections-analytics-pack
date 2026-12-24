-- P61 (SAMPLE): cash-at-risk forecast under stated recovery assumptions
-- (cumulative share of bucket collected within 30/60/90 days) and
-- top-debtor concentration. Assumptions, not guarantees: docs/method.md.
WITH buckets AS (
    SELECT ageing_bucket, SUM(outstanding_pkr) AS amt
    FROM invoice_balances WHERE outstanding_pkr > 0
    GROUP BY ageing_bucket
), rates(bucket, r30, r60, r90) AS (
    VALUES ('Current', 0.92, 0.97, 0.99), ('1-30', 0.78, 0.90, 0.95),
           ('31-60', 0.58, 0.76, 0.86), ('61-90', 0.38, 0.56, 0.68),
           ('90+', 0.18, 0.30, 0.42)
)
SELECT b.ageing_bucket, b.amt AS outstanding_pkr,
       ROUND(b.amt * r.r30) AS expected_30d_pkr,
       ROUND(b.amt * r.r60) AS expected_60d_pkr,
       ROUND(b.amt * r.r90) AS expected_90d_pkr,
       ROUND(b.amt * (1 - r.r90)) AS at_risk_after_90d_pkr
FROM buckets b JOIN rates r ON r.bucket = b.ageing_bucket;

-- Concentration: top 10 debtors' share of total outstanding.
SELECT customer_id, SUM(outstanding_pkr) AS outstanding_pkr,
       ROUND(100.0 * SUM(outstanding_pkr)
             / (SELECT SUM(outstanding_pkr) FROM invoice_balances), 2)
           AS share_of_outstanding_pct
FROM invoice_balances
GROUP BY customer_id
ORDER BY outstanding_pkr DESC
LIMIT 10;
