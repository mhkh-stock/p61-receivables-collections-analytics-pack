"""Data-quality rules as code over raw SAMPLE rows (P61)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "outputs"


def run():
    cust = pd.read_csv(RAW / "customers_SAMPLE.csv")
    inv = pd.read_csv(RAW / "invoices_SAMPLE.csv", parse_dates=["invoice_date", "due_date"])
    pay = pd.read_csv(RAW / "payments_SAMPLE.csv", parse_dates=["payment_date"])
    paid = pay.groupby("invoice_id")["amount_pkr"].sum()
    inv_paid = inv.set_index("invoice_id")["amount_pkr"]
    rules = []

    def rule(name, ok, detail):
        rules.append({"rule": name, "passed": bool(ok), "detail": detail})

    rule("customer_id unique", cust["customer_id"].is_unique, len(cust))
    rule("invoice_id unique", inv["invoice_id"].is_unique, len(inv))
    rule("payment_id unique", pay["payment_id"].is_unique, len(pay))
    rule("every invoice customer exists",
         inv["customer_id"].isin(cust["customer_id"]).all(), "")
    rule("every payment invoice exists",
         pay["invoice_id"].isin(inv["invoice_id"]).all(), "")
    rule("every payment customer matches invoice customer",
         pay.merge(inv[["invoice_id", "customer_id"]], on="invoice_id",
                   suffixes=("", "_inv"))
         .eval("customer_id == customer_id_inv").all(), "")
    rule("invoice amounts positive", (inv["amount_pkr"] > 0).all(),
         int(inv["amount_pkr"].min()))
    rule("payment amounts positive", (pay["amount_pkr"] > 0).all(),
         int(pay["amount_pkr"].min()))
    rule("no invoice overpaid",
         (paid.reindex(inv_paid.index).fillna(0) <= inv_paid).all(), "")
    rule("due_date = invoice_date + terms_days",
         ((inv["due_date"] - inv["invoice_date"]).dt.days
          == inv["terms_days"]).all(), "")
    rule("terms in {15,30,45}", set(inv["terms_days"]) <= {15, 30, 45},
         sorted(set(inv["terms_days"])))
    rule("no payment before invoice date",
         pay.merge(inv[["invoice_id", "invoice_date"]], on="invoice_id")
         .eval("payment_date >= invoice_date").all(), "")
    rule("no payment after as-of 2026-12-24",
         (pay["payment_date"] <= "2026-12-24").all(),
         str(pay["payment_date"].max().date()))
    rule("no invoice after 2026-12-20",
         (inv["invoice_date"] <= "2026-12-20").all(),
         str(inv["invoice_date"].max().date()))
    rule("no invoice before 2026-01-01",
         (inv["invoice_date"] >= "2026-01-01").all(),
         str(inv["invoice_date"].min().date()))
    rule("credit limits positive", (cust["credit_limit_pkr"] > 0).all(), "")
    rule("collectors: exactly 5", cust["collector"].nunique() == 5,
         cust["collector"].nunique())
    rule("regions: exactly 5", cust["region"].nunique() == 5,
         cust["region"].nunique())
    rule("customer types: exactly 5", cust["customer_type"].nunique() == 5,
         cust["customer_type"].nunique())
    rule("invoice collector matches customer collector",
         inv.merge(cust[["customer_id", "collector"]], on="customer_id",
                   suffixes=("", "_cust"))
         .eval("collector == collector_cust").all(), "")
    rule("payment methods in known set",
         set(pay["method"]) <= {"Bank transfer", "Cash", "Cheque",
                                "Mobile wallet"}, sorted(set(pay["method"])))
    rule("no missing values anywhere",
         not (cust.isna().any().any() or inv.isna().any().any()
              or pay.isna().any().any()), "")
    rule("SAMPLE label on every customer name",
         cust["customer_name"].str.contains(r"\(SAMPLE\)").all(), "")
    rule("billed - collected = outstanding identity holds",
         int(inv["amount_pkr"].sum()) - int(pay["amount_pkr"].sum())
         == int((inv_paid - paid.reindex(inv_paid.index).fillna(0)).sum()), "")
    df = pd.DataFrame(rules)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "data_quality_SAMPLE.csv", index=False)
    return df


if __name__ == "__main__":
    d = run()
    print(f"{int(d['passed'].sum())}/{len(d)} rules pass")
