"""Build SQLite DB + all receivables metrics/outputs (P61 SAMPLE)."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

import receivables_model as rm

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "outputs"
DB = ROOT / "data" / "processed" / "potohar_SAMPLE.db"


def build_db(cust, inv, pay):
    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "sql/00_schema.sql").read_text())
    cust.to_sql("customers", con, index=False, if_exists="append")
    inv.to_sql("invoices", con, index=False, if_exists="append")
    pay.to_sql("payments", con, index=False, if_exists="append")
    con.commit()
    return con


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    cust = pd.read_csv(RAW / "customers_SAMPLE.csv")
    inv = pd.read_csv(RAW / "invoices_SAMPLE.csv", parse_dates=["invoice_date", "due_date"])
    pay = pd.read_csv(RAW / "payments_SAMPLE.csv", parse_dates=["payment_date"])
    con = build_db(cust, pd.read_csv(RAW / "invoices_SAMPLE.csv"),
                   pd.read_csv(RAW / "payments_SAMPLE.csv"))
    con.close()

    paid = pay.groupby("invoice_id")["amount_pkr"].sum().rename("paid_pkr")
    inv = inv.join(paid, on="invoice_id")
    inv["paid_pkr"] = inv["paid_pkr"].fillna(0).astype(int)
    inv["outstanding_pkr"] = inv["amount_pkr"] - inv["paid_pkr"]
    inv["days_overdue"] = (pd.Timestamp(rm.AS_OF) - inv["due_date"]).dt.days
    inv["ageing_bucket"] = [rm.bucket_for(d) if o > 0 else "Paid"
                            for d, o in zip(inv["days_overdue"], inv["outstanding_pkr"])]
    open_inv = inv[inv["outstanding_pkr"] > 0]

    billed, collected = int(inv["amount_pkr"].sum()), int(pay["amount_pkr"].sum())
    outstanding = int(inv["outstanding_pkr"].sum())
    assert billed - collected == outstanding
    overdue = int(open_inv.loc[open_inv["ageing_bucket"] != "Current",
                               "outstanding_pkr"].sum())
    period_days = (rm.AS_OF - rm.PERIOD_START).days + 1  # 358
    trailing = inv[inv["invoice_date"] >= pd.Timestamp(rm.AS_OF) - pd.Timedelta(days=89)]
    dso_period = rm.dso(outstanding, billed, period_days)
    dso_90 = rm.dso(outstanding, int(trailing["amount_pkr"].sum()), 90)

    # ageing
    ageing = (open_inv.groupby("ageing_bucket")
              .agg(open_invoices=("invoice_id", "count"),
                   outstanding_pkr=("outstanding_pkr", "sum"),
                   customers=("customer_id", "nunique"))
              .reindex(rm.BUCKETS).fillna(0).reset_index())
    ageing[["open_invoices", "outstanding_pkr", "customers"]] = \
        ageing[["open_invoices", "outstanding_pkr", "customers"]].astype(int)
    ageing["share_of_outstanding_pct"] = (100 * ageing["outstanding_pkr"] / outstanding).round(2)
    ageing.to_csv(OUT / "ageing_buckets_SAMPLE.csv", index=False)
    bucket_amounts = dict(zip(ageing["ageing_bucket"], ageing["outstanding_pkr"]))

    # customer balances + behaviour
    paym = pay.merge(inv[["invoice_id", "due_date"]], on="invoice_id")
    paym["days_late"] = (paym["payment_date"] - paym["due_date"]).dt.days
    paym["on_time_pkr"] = paym["amount_pkr"].where(paym["days_late"] <= 0, 0)
    paym["late_x_amt"] = paym["days_late"].clip(lower=0) * paym["amount_pkr"]
    cust_pay = paym.groupby("customer_id").agg(
        on_time_pkr=("on_time_pkr", "sum"), late_x_amt=("late_x_amt", "sum"),
        paid_for_late=("amount_pkr", "sum"))
    cust_inv = inv.groupby("customer_id").agg(
        invoices=("invoice_id", "count"), billed_pkr=("amount_pkr", "sum"),
        paid_pkr=("paid_pkr", "sum"), outstanding_pkr=("outstanding_pkr", "sum"))
    cust_over = (open_inv[open_inv["ageing_bucket"] != "Current"]
                 .groupby("customer_id")["outstanding_pkr"].sum()
                 .rename("overdue_pkr"))
    cb = cust.set_index("customer_id").join(cust_inv).join(cust_pay).join(cust_over)
    cb[["on_time_pkr", "late_x_amt", "paid_for_late", "overdue_pkr"]] = \
        cb[["on_time_pkr", "late_x_amt", "paid_for_late", "overdue_pkr"]].fillna(0)
    cb["on_time_share_pct"] = (100 * cb["on_time_pkr"] / cb["billed_pkr"]).round(2)
    cb["avg_days_late"] = (cb["late_x_amt"] / cb["paid_for_late"].replace(0, pd.NA)).fillna(0).astype(float)  # unrounded: segment thresholds use exact value
    cb["overdue_share_pct"] = (100 * cb["overdue_pkr"] / cb["billed_pkr"]).round(2)
    cb["collection_rate_pct"] = (100 * cb["paid_pkr"] / cb["billed_pkr"]).round(2)
    cb["credit_utilisation_pct"] = (100 * cb["outstanding_pkr"] / cb["credit_limit_pkr"]).round(2)
    cb["segment"] = [rm.behaviour_segment(r.avg_days_late,
                                          r.overdue_share_pct / 100)
                     for r in cb.itertuples()]
    cb = cb.reset_index().sort_values("outstanding_pkr", ascending=False)
    for c in ("invoices", "billed_pkr", "paid_pkr", "outstanding_pkr",
              "overdue_pkr"):
        cb[c] = cb[c].fillna(0).astype(int)
    cb_out = cb[["customer_id", "customer_name", "customer_type", "region",
                 "collector", "terms_days", "credit_limit_pkr", "invoices",
                 "billed_pkr", "paid_pkr", "outstanding_pkr", "overdue_pkr",
                 "on_time_share_pct", "avg_days_late", "collection_rate_pct",
                 "credit_utilisation_pct", "segment"]]
    cb_out = cb_out.copy()
    cb_out["avg_days_late"] = cb_out["avg_days_late"].round(1)
    cb_out.to_csv(OUT / "customer_balances_SAMPLE.csv", index=False)

    segments = (cb.groupby("segment").agg(
        customers=("customer_id", "count"), billed_pkr=("billed_pkr", "sum"),
        paid_pkr=("paid_pkr", "sum"), outstanding_pkr=("outstanding_pkr", "sum"),
        overdue_pkr=("overdue_pkr", "sum")).reindex(
        ["Prompt", "Reliable", "Slow", "Chronic / at-risk"]).fillna(0).reset_index())
    for c in segments.columns[1:]:
        segments[c] = segments[c].astype(int)
    segments["collection_rate_pct"] = (100 * segments["paid_pkr"] / segments["billed_pkr"]).round(2)
    segments["share_of_outstanding_pct"] = (100 * segments["outstanding_pkr"] / outstanding).round(2)
    segments.to_csv(OUT / "payment_segments_SAMPLE.csv", index=False)

    # collectors
    fully = inv[inv["outstanding_pkr"] == 0]
    coll = inv.groupby("collector").agg(
        invoices=("invoice_id", "count"), billed_pkr=("amount_pkr", "sum"),
        collected_pkr=("paid_pkr", "sum"), outstanding_pkr=("outstanding_pkr", "sum"))
    coll["overdue_pkr"] = (open_inv[open_inv["ageing_bucket"] != "Current"]
                           .groupby("collector")["outstanding_pkr"].sum())
    coll["fully_paid_invoices"] = fully.groupby("collector")["invoice_id"].count()
    coll = coll.fillna(0)
    for c in coll.columns:
        coll[c] = coll[c].astype(int)
    coll["collection_rate_pct"] = (100 * coll["collected_pkr"] / coll["billed_pkr"]).round(2)
    coll["overdue_share_of_outstanding_pct"] = (
        100 * coll["overdue_pkr"] / coll["outstanding_pkr"]).round(2)
    coll["fully_paid_pct"] = (100 * coll["fully_paid_invoices"] / coll["invoices"]).round(2)
    coll = coll.reset_index().sort_values("collection_rate_pct")
    coll.to_csv(OUT / "collector_effectiveness_SAMPLE.csv", index=False)

    # monthly billed vs collected
    mb = inv.groupby(inv["invoice_date"].dt.to_period("M"))["amount_pkr"].sum()
    mc = pay.groupby(pay["payment_date"].dt.to_period("M"))["amount_pkr"].sum()
    monthly = pd.DataFrame({"billed_pkr": mb, "collected_pkr": mc}).fillna(0).astype(int)
    monthly.index = monthly.index.astype(str)
    monthly = monthly.reset_index().rename(columns={"index": "month"})
    monthly["net_pkr"] = monthly["collected_pkr"] - monthly["billed_pkr"]
    monthly.to_csv(OUT / "monthly_billed_collected_SAMPLE.csv", index=False)

    # forecast (stated assumptions)
    exp = rm.expected_collections(bucket_amounts)
    fc = ageing[["ageing_bucket", "outstanding_pkr"]].copy()
    for i, h in enumerate((30, 60, 90)):
        fc[f"recovery_{h}d_pct"] = [100 * rm.RECOVERY[b][i] for b in fc["ageing_bucket"]]
        fc[f"expected_{h}d_pkr"] = [round(a * rm.RECOVERY[b][i])
                                    for a, b in zip(fc["outstanding_pkr"], fc["ageing_bucket"])]
    fc["at_risk_after_90d_pkr"] = fc["outstanding_pkr"] - fc["expected_90d_pkr"]
    fc.to_csv(OUT / "cash_forecast_SAMPLE.csv", index=False)
    cash_at_risk = outstanding - round(exp[90])

    top = cb_out.head(10).copy()
    top["share_of_outstanding_pct"] = (100 * top["outstanding_pkr"] / outstanding).round(2)
    top[["customer_id", "customer_name", "region", "collector", "segment",
         "outstanding_pkr", "overdue_pkr", "share_of_outstanding_pct",
         "credit_utilisation_pct"]].to_csv(OUT / "top_debtors_SAMPLE.csv", index=False)

    worst = segments.sort_values("collection_rate_pct").iloc[0]
    summary = {
        "sample": True,
        "business": "Potohar Wholesale Distribution, Rawalpindi (SAMPLE, fictional)",
        "as_of": str(rm.AS_OF), "period_start": str(rm.PERIOD_START),
        "period_days": period_days, "seed": 61,
        "customers": int(len(cust)), "invoices": int(len(inv)),
        "payments": int(len(pay)),
        "billed_pkr": billed, "collected_pkr": collected,
        "outstanding_pkr": outstanding, "overdue_pkr": overdue,
        "collection_rate_pct": round(100 * collected / billed, 2),
        "overdue_share_of_outstanding_pct": round(100 * overdue / outstanding, 2),
        "dso_period_days": round(dso_period, 2),
        "dso_trailing_90_days": round(dso_90, 2),
        "trailing_90_billed_pkr": int(trailing["amount_pkr"].sum()),
        "open_invoices": int(len(open_inv)),
        "fully_paid_invoices": int(len(fully)),
        "ageing_pkr": {b: int(bucket_amounts.get(b, 0)) for b in rm.BUCKETS},
        "ageing_share_pct": {r.ageing_bucket: float(r.share_of_outstanding_pct)
                             for r in ageing.itertuples()},
        "worst_segment": str(worst["segment"]),
        "worst_segment_customers": int(worst["customers"]),
        "worst_segment_collection_rate_pct": float(worst["collection_rate_pct"]),
        "worst_segment_outstanding_pkr": int(worst["outstanding_pkr"]),
        "weakest_collector": str(coll.iloc[0]["collector"]),
        "weakest_collector_rate_pct": float(coll.iloc[0]["collection_rate_pct"]),
        "expected_collections_30d_pkr": round(exp[30]),
        "expected_collections_60d_pkr": round(exp[60]),
        "expected_collections_90d_pkr": round(exp[90]),
        "cash_at_risk_after_90d_pkr": int(cash_at_risk),
        "top10_debtor_share_pct": round(100 * int(top["outstanding_pkr"].sum()) / outstanding, 2),
        "customers_over_credit_limit": int((cb["credit_utilisation_pct"] > 100).sum()),
        "verification_checks": 0,
    }
    (OUT / "receivables_summary_SAMPLE.json").write_text(
        json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
