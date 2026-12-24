-- P61 Receivables & Collections (SAMPLE) — schema + balance view.
-- As-of date for ageing: 2026-12-24.
DROP VIEW IF EXISTS invoice_balances;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_type TEXT NOT NULL,
    region TEXT NOT NULL,
    collector TEXT NOT NULL,
    terms_days INTEGER NOT NULL,
    credit_limit_pkr INTEGER NOT NULL,
    opened_year INTEGER NOT NULL
);

CREATE TABLE invoices (
    invoice_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(customer_id),
    invoice_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    terms_days INTEGER NOT NULL,
    amount_pkr INTEGER NOT NULL,
    collector TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    invoice_id TEXT NOT NULL REFERENCES invoices(invoice_id),
    customer_id TEXT NOT NULL,
    payment_date TEXT NOT NULL,
    amount_pkr INTEGER NOT NULL,
    method TEXT NOT NULL,
    collector TEXT NOT NULL
);

CREATE VIEW invoice_balances AS
SELECT
    i.invoice_id, i.customer_id, i.invoice_date, i.due_date,
    i.terms_days, i.amount_pkr, i.collector, i.region,
    COALESCE(SUM(p.amount_pkr), 0) AS paid_pkr,
    i.amount_pkr - COALESCE(SUM(p.amount_pkr), 0) AS outstanding_pkr,
    CAST(julianday('2026-12-24') - julianday(i.due_date) AS INTEGER)
        AS days_overdue,
    CASE
        WHEN i.amount_pkr - COALESCE(SUM(p.amount_pkr), 0) <= 0 THEN 'Paid'
        WHEN julianday('2026-12-24') - julianday(i.due_date) <= 0 THEN 'Current'
        WHEN julianday('2026-12-24') - julianday(i.due_date) <= 30 THEN '1-30'
        WHEN julianday('2026-12-24') - julianday(i.due_date) <= 60 THEN '31-60'
        WHEN julianday('2026-12-24') - julianday(i.due_date) <= 90 THEN '61-90'
        ELSE '90+'
    END AS ageing_bucket
FROM invoices i
LEFT JOIN payments p ON p.invoice_id = i.invoice_id
GROUP BY i.invoice_id;
