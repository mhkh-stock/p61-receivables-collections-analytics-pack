"""Pure receivables definitions (P61 SAMPLE). Single source for buckets,
DSO, behaviour segments and the cash-at-risk forecast assumptions."""
from datetime import date

AS_OF = date(2026, 12, 24)
PERIOD_START = date(2026, 1, 1)
BUCKETS = ["Current", "1-30", "31-60", "61-90", "90+"]

# Stated ASSUMPTIONS (not fitted guarantees): cumulative share of each
# ageing bucket's outstanding expected to be collected within 30/60/90
# days after the as-of date. See docs/method.md.
RECOVERY = {  # bucket: (30d, 60d, 90d)
    "Current": (0.92, 0.97, 0.99),
    "1-30": (0.78, 0.90, 0.95),
    "31-60": (0.58, 0.76, 0.86),
    "61-90": (0.38, 0.56, 0.68),
    "90+": (0.18, 0.30, 0.42),
}


def bucket_for(days_overdue):
    """Ageing bucket by days past due date (<=0 means not yet due)."""
    d = int(days_overdue)
    if d <= 0:
        return "Current"
    if d <= 30:
        return "1-30"
    if d <= 60:
        return "31-60"
    if d <= 90:
        return "61-90"
    return "90+"


def dso(outstanding, credit_sales, days):
    """Days Sales Outstanding = (receivables / credit sales) x days."""
    if credit_sales <= 0 or days <= 0:
        return 0.0
    return outstanding / credit_sales * days


def behaviour_segment(avg_days_late, overdue_share):
    """Customer payment-behaviour segment. avg_days_late is the
    amount-weighted mean days past due date across payments received
    (on-time payments count 0); overdue_share is overdue outstanding
    as a fraction of billed. On-time share is reported alongside."""
    if avg_days_late <= 3 and overdue_share <= 0.05:
        return "Prompt"
    if avg_days_late <= 15 and overdue_share <= 0.15:
        return "Reliable"
    if avg_days_late <= 40:
        return "Slow"
    return "Chronic / at-risk"


def expected_collections(bucket_amounts):
    """bucket_amounts: dict bucket->outstanding. Returns dict horizon->PKR
    expected collected (cumulative) under RECOVERY assumptions."""
    out = {}
    for i, h in enumerate((30, 60, 90)):
        out[h] = sum(bucket_amounts.get(b, 0) * RECOVERY[b][i]
                     for b in BUCKETS)
    return out
