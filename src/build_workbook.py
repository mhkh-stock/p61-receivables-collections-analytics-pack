"""Live-formula Excel workbook (P61 SAMPLE). Classic functions only
(SUM/IF/ROUND/AVERAGE) — no post-2007 functions, so no _xlfn. risk."""
import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
NAVY, TEAL = "1F3864", "2E7D5B"
HDR = PatternFill("solid", fgColor=NAVY)
HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE = Font(color=NAVY, bold=True, size=14)
BOLD = Font(bold=True, size=11)
PKR, PCT = '#,##0', '0.00'


def sheet_from_df(wb, title, df, widths=None, money_cols=()):
    ws = wb.create_sheet(title)
    ws["A1"] = f"{title} (SAMPLE — Potohar Wholesale Distribution, fictional)"
    ws["A1"].font = Font(color=NAVY, bold=True, size=12)
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(row=3, column=j, value=col)
        c.fill, c.font = HDR, HDR_FONT
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, row in enumerate(df.itertuples(index=False), 4):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            if df.columns[j - 1] in money_cols:
                c.number_format = PKR
    for j, col in enumerate(df.columns, 1):
        w = (widths or {}).get(col, max(13, min(34, len(str(col)) + 4)))
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A4"
    ws.auto_filter.ref = f"A3:{get_column_letter(len(df.columns))}{3 + len(df)}"
    return ws


def build():
    s = json.loads((OUT / "receivables_summary_SAMPLE.json").read_text())
    ageing = pd.read_csv(OUT / "ageing_buckets_SAMPLE.csv")
    cust = pd.read_csv(OUT / "customer_balances_SAMPLE.csv")
    coll = pd.read_csv(OUT / "collector_effectiveness_SAMPLE.csv")
    seg = pd.read_csv(OUT / "payment_segments_SAMPLE.csv")
    monthly = pd.read_csv(OUT / "monthly_billed_collected_SAMPLE.csv")
    fc = pd.read_csv(OUT / "cash_forecast_SAMPLE.csv")
    dq = pd.read_csv(OUT / "data_quality_SAMPLE.csv")

    wb = Workbook()
    ws = wb.active
    ws.title = "Dashboard"
    ws.column_dimensions["A"].width = 52
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 60
    ws["A1"] = "P61 Receivables & Collections — Dashboard (SAMPLE)"
    ws["A1"].font = TITLE
    ws["A2"] = ("Potohar Wholesale Distribution, Rawalpindi — fictional. "
                "As of 24 Dec 2026. Yellow cells are live formulas.")
    n_cust, n_age = len(cust), len(ageing)
    rows = [
        ("Billed 2026 (PKR)", f"=SUM(Customers!I4:I{3 + n_cust})", PKR),
        ("Collected (PKR)", f"=SUM(Customers!J4:J{3 + n_cust})", PKR),
        ("Outstanding (PKR)", f"=SUM(Ageing!C4:C{3 + n_age})", PKR),
        ("Outstanding check: billed - collected (PKR)", "=B4-B5", PKR),
        ("Overdue outstanding (PKR)", f"=SUM(Ageing!C5:C{3 + n_age})", PKR),
        ("Collection rate %", "=IF(B4=0,0,ROUND(100*B5/B4,2))", PCT),
        ("Overdue share of outstanding %", "=IF(B6=0,0,ROUND(100*B8/B6,2))", PCT),
        ("DSO, period 358 days", "=IF(B4=0,0,ROUND(B6/B4*358,2))", PCT),
        ("90+ bucket (PKR)", f"=Ageing!C{3 + n_age}", PKR),
        ("Expected collected, next 30d (PKR)", "=SUM(Forecast!D4:D8)", PKR),
        ("Expected collected, next 90d (PKR)", "=SUM(Forecast!H4:H8)", PKR),
        ("Cash at risk after 90d (PKR)", "=B6-B14", PKR),
        ("Customers", f"=COUNTA(Customers!A4:A{3 + n_cust})", '0'),
        ("Verification checks passed (pipeline)", s["verification_checks"], '0'),
    ]
    yellow = PatternFill("solid", fgColor="FFF2CC")
    r = 4
    for label, val, fmt in rows:
        ws.cell(row=r, column=1, value=label).font = BOLD
        c = ws.cell(row=r, column=2, value=val)
        c.number_format = fmt
        if isinstance(val, str) and val.startswith("="):
            c.fill = yellow
        r += 1
    ws["C4"] = "DSO = (outstanding / credit sales) x days. Forecast uses"
    ws["C5"] = "stated recovery assumptions per bucket (Forecast sheet);"
    ws["C6"] = "it is an assumption-based estimate, not a guarantee."
    ws["C8"] = "Ageing = days past due date, outstanding balance only."

    sheet_from_df(wb, "Ageing", ageing,
                  money_cols=("outstanding_pkr",))
    sheet_from_df(wb, "Customers", cust,
                  {"customer_name": 38},
                  money_cols=("credit_limit_pkr", "billed_pkr", "paid_pkr",
                              "outstanding_pkr", "overdue_pkr"))
    sheet_from_df(wb, "Collectors", coll,
                  money_cols=("billed_pkr", "collected_pkr",
                              "outstanding_pkr", "overdue_pkr"))
    sheet_from_df(wb, "Segments", seg,
                  money_cols=("billed_pkr", "paid_pkr", "outstanding_pkr",
                              "overdue_pkr"))
    sheet_from_df(wb, "Monthly", monthly,
                  money_cols=("billed_pkr", "collected_pkr", "net_pkr"))
    ws_f = sheet_from_df(wb, "Forecast", fc,
                         money_cols=("outstanding_pkr", "expected_30d_pkr",
                                     "expected_60d_pkr", "expected_90d_pkr",
                                     "at_risk_after_90d_pkr"))
    # CSV order: A bucket, B outstanding, C rec30%, D exp30, E rec60%,
    # F exp60, G rec90%, H exp90, I at-risk. Live formulas overwrite D/F/H/I.
    for i in range(4, 4 + len(fc)):
        ws_f.cell(row=i, column=4).value = f"=ROUND(B{i}*C{i}/100,0)"
        ws_f.cell(row=i, column=6).value = f"=ROUND(B{i}*E{i}/100,0)"
        ws_f.cell(row=i, column=8).value = f"=ROUND(B{i}*G{i}/100,0)"
        ws_f.cell(row=i, column=9).value = f"=B{i}-H{i}"
    sheet_from_df(wb, "Data quality", dq, {"rule": 58, "detail": 30})

    ws = wb.create_sheet("Notes & definitions")
    ws.column_dimensions["A"].width = 110
    notes = [
        "P61 Receivables & Collections Analytics Pack (SAMPLE)",
        "Business: Potohar Wholesale Distribution, Rawalpindi — fictional.",
        "Data: synthetic, seed 61, as of 24 Dec 2026. Never real client work.",
        "Ageing bucket = days past due date on the outstanding balance:",
        "  Current (not yet due), 1-30, 31-60, 61-90, 90+.",
        "DSO = (outstanding / credit sales in period) x days in period.",
        "  Period DSO uses 1 Jan-24 Dec 2026 (358 days); trailing-90 DSO",
        "  uses sales invoiced in the last 90 days against total outstanding.",
        "Segments from on-time share, amount-weighted avg days late and",
        "  overdue share of billed (docs/method.md gives exact thresholds).",
        "Forecast: cumulative recovery assumptions per bucket (Forecast",
        "  sheet). Assumption-based estimate with sensitivity in the PDF;",
        "  NOT a guarantee of collection.",
        "Yellow Dashboard/Forecast cells are live Excel formulas.",
    ]
    for i, t in enumerate(notes, 1):
        c = ws.cell(row=i, column=1, value=t)
        if i == 1:
            c.font = TITLE
    path = OUT / "receivables_workbook_SAMPLE.xlsx"
    wb.save(path)
    return path


if __name__ == "__main__":
    print(build())
