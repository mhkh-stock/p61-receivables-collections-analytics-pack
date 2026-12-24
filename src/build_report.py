"""PDF report (P61 SAMPLE) via reportlab."""
import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
NAVY = colors.HexColor("#1F3864")


def fmt(n):
    return f"{int(round(n)):,}"


def table(df, cols, headers, money=()):
    data = [headers]
    for r in df.itertuples(index=False):
        d = r._asdict()
        data.append([fmt(d[c]) if c in money else
                     (f"{d[c]:.2f}" if isinstance(d[c], float) else str(d[c]))
                     for c in cols])
    t = Table(data, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B9C4D4")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EDF1F7")]),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ]))
    return t


def build():
    s = json.loads((OUT / "receivables_summary_SAMPLE.json").read_text())
    ageing = pd.read_csv(OUT / "ageing_buckets_SAMPLE.csv")
    coll = pd.read_csv(OUT / "collector_effectiveness_SAMPLE.csv")
    seg = pd.read_csv(OUT / "payment_segments_SAMPLE.csv")
    fc = pd.read_csv(OUT / "cash_forecast_SAMPLE.csv")
    top = pd.read_csv(OUT / "top_debtors_SAMPLE.csv")
    st = getSampleStyleSheet()
    h1, h2, body = st["Title"], st["Heading2"], st["BodyText"]
    body.leading = 15
    story = [
        Paragraph("Receivables &amp; Collections Analytics (SAMPLE)", h1),
        Paragraph("Potohar Wholesale Distribution, Rawalpindi — fictional "
                  "FMCG wholesaler. Synthetic data (seed 61), as of "
                  "24 December 2026. This is a sample delivery on demo "
                  "data, never real client work.", body),
        Spacer(1, 4 * mm),
        Paragraph("Headlines", h2),
        Paragraph(
            f"{s['invoices']:,} invoices to {s['customers']} customers; "
            f"billed PKR {fmt(s['billed_pkr'])}, collected PKR "
            f"{fmt(s['collected_pkr'])} ({s['collection_rate_pct']:.2f}%), "
            f"outstanding PKR {fmt(s['outstanding_pkr'])} of which overdue "
            f"PKR {fmt(s['overdue_pkr'])} "
            f"({s['overdue_share_of_outstanding_pct']:.2f}% of outstanding). "
            f"DSO is {s['dso_period_days']:.2f} days on the 358-day period "
            f"formula and {s['dso_trailing_90_days']:.2f} days trailing-90. "
            f"The {s['worst_segment']} segment ({s['worst_segment_customers']} "
            f"customers) collects only "
            f"{s['worst_segment_collection_rate_pct']:.2f}% of billed and "
            f"holds PKR {fmt(s['worst_segment_outstanding_pkr'])} "
            f"outstanding. Weakest collector: {s['weakest_collector']} at "
            f"{s['weakest_collector_rate_pct']:.2f}%.", body),
        Spacer(1, 3 * mm),
        Paragraph("Ageing — days past due date, outstanding balance only", h2),
        table(ageing, ["ageing_bucket", "open_invoices", "outstanding_pkr",
                       "share_of_outstanding_pct"],
              ["Bucket", "Open invoices", "Outstanding PKR", "Share %"],
              money=("outstanding_pkr",)),
        Spacer(1, 3 * mm),
        Image(str(OUT / "ageing_buckets_SAMPLE.png"), width=155 * mm,
              height=90 * mm),
        PageBreak(),
        Paragraph("Monthly billed vs collected", h2),
        Image(str(OUT / "monthly_billed_collected_SAMPLE.png"),
              width=170 * mm, height=85 * mm),
        Paragraph("Payment-behaviour segments", h2),
        Paragraph("Segments use on-time share of billed, amount-weighted "
                  "average days late and overdue share of billed "
                  "(thresholds in docs/method.md).", body),
        table(seg, ["segment", "customers", "billed_pkr", "outstanding_pkr",
                    "collection_rate_pct", "share_of_outstanding_pct"],
              ["Segment", "Customers", "Billed PKR", "Outstanding PKR",
               "Collected %", "Share of outst. %"],
              money=("billed_pkr", "outstanding_pkr")),
        Spacer(1, 3 * mm),
        Image(str(OUT / "payment_segments_SAMPLE.png"), width=155 * mm,
              height=90 * mm),
        PageBreak(),
        Paragraph("Collector effectiveness", h2),
        table(coll, ["collector", "invoices", "billed_pkr",
                     "collection_rate_pct", "overdue_pkr",
                     "overdue_share_of_outstanding_pct"],
              ["Collector", "Invoices", "Billed PKR", "Collected %",
               "Overdue PKR", "Overdue % of outst."],
              money=("billed_pkr", "overdue_pkr")),
        Spacer(1, 3 * mm),
        Paragraph("Top debtors (concentration)", h2),
        Paragraph(f"The top 10 debtors hold "
                  f"{s['top10_debtor_share_pct']:.2f}% of outstanding; "
                  f"{s['customers_over_credit_limit']} customers are over "
                  f"their credit limit on outstanding balance.", body),
        table(top, ["customer_name", "segment", "outstanding_pkr",
                    "share_of_outstanding_pct", "credit_utilisation_pct"],
              ["Customer", "Segment", "Outstanding PKR", "Share %",
               "Credit used %"], money=("outstanding_pkr",)),
        PageBreak(),
        Paragraph("Cash-at-risk forecast (assumption-based)", h2),
        Paragraph(
            "Expected collections apply stated cumulative recovery "
            "assumptions per ageing bucket (Current 92/97/99%, 1-30 "
            "78/90/95%, 31-60 58/76/86%, 61-90 38/56/68%, 90+ 18/30/42% "
            "within 30/60/90 days). These are planning assumptions, not "
            "fitted estimates and not a guarantee. Sensitivity: shifting "
            "every 90-day recovery rate by 10 percentage points moves "
            f"expected 90-day collections by about PKR "
            f"{fmt(0.10 * s['outstanding_pkr'])} either way.", body),
        Spacer(1, 2 * mm),
        table(fc, ["ageing_bucket", "outstanding_pkr", "expected_30d_pkr",
                   "expected_60d_pkr", "expected_90d_pkr",
                   "at_risk_after_90d_pkr"],
              ["Bucket", "Outstanding", "Exp. 30d", "Exp. 60d", "Exp. 90d",
               "At risk after 90d"],
              money=("outstanding_pkr", "expected_30d_pkr", "expected_60d_pkr",
                     "expected_90d_pkr", "at_risk_after_90d_pkr")),
        Spacer(1, 3 * mm),
        Paragraph(
            f"Expected: PKR {fmt(s['expected_collections_30d_pkr'])} in "
            f"30 days, PKR {fmt(s['expected_collections_60d_pkr'])} in 60, "
            f"PKR {fmt(s['expected_collections_90d_pkr'])} in 90; cash at "
            f"risk after 90 days PKR {fmt(s['cash_at_risk_after_90d_pkr'])}.",
            body),
        Image(str(OUT / "cash_forecast_SAMPLE.png"), width=155 * mm,
              height=95 * mm),
        Spacer(1, 3 * mm),
        Paragraph("Method, limits and verification", h2),
        Paragraph(
            "DSO = (outstanding / credit sales) x days. Ageing is by days "
            "past due date on the unpaid balance, so part-paid invoices "
            "age only on what remains. No write-offs, credit notes, "
            "discounts or post-dated-cheque dishonours are modelled; a "
            "real engagement must agree those treatments first. "
            f"Verification: {s['verification_checks']} independent checks "
            "(dict-loop recomputation, SQL in sql/, output reconciliation, "
            "hand-computed variants, workbook formulas) — see "
            "src/checks.py.", body),
    ]
    path = OUT / "receivables_report_SAMPLE.pdf"
    SimpleDocTemplate(str(path), pagesize=A4,
                      title="P61 Receivables & Collections (SAMPLE)",
                      author="Muhammad Hashir").build(story)
    return path


if __name__ == "__main__":
    print(build())
