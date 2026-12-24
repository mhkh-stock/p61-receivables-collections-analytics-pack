"""Generate deterministic SAMPLE receivables data (seed 61).

Potohar Wholesale Distribution, Rawalpindi — fictional FMCG wholesaler.
Planted patterns (stated openly): a Chronic customer minority that pays
very late / partly, one weaker collector territory (South), December
sales peak, and a handful of large 90+ balances.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
AS_OF = date(2026, 12, 24)

REGIONS = ["Rawalpindi", "Islamabad", "Attock", "Jhelum", "Chakwal"]
COLLECTORS = {  # region -> collector (SAMPLE names)
    "Rawalpindi": "Collector A (SAMPLE)",
    "Islamabad": "Collector B (SAMPLE)",
    "Attock": "Collector C (SAMPLE)",
    "Jhelum": "Collector D (SAMPLE)",
    "Chakwal": "Collector E (SAMPLE)",
}
TYPES = ["General Store", "Supermarket", "Pharmacy", "Hotel / Cafe",
         "Institutional"]
# latent behaviour: (weight, mean days late vs due, sd, pay-in-full prob,
#                    partial-payment share range)
BEHAVIOUR = {
    "prompt": (0.36, -4, 3, 0.98, (0.9, 1.0)),
    "standard": (0.38, 6, 7, 0.94, (0.75, 1.0)),
    "slow": (0.19, 30, 15, 0.80, (0.5, 0.9)),
    "chronic": (0.07, 80, 40, 0.50, (0.25, 0.65)),
}


def generate():
    rng = random.Random(61)
    RAW.mkdir(parents=True, exist_ok=True)
    customers, latent = [], {}
    for i in range(1, 121):
        region = rng.choices(REGIONS, weights=[34, 26, 14, 14, 12])[0]
        ctype = rng.choices(TYPES, weights=[42, 20, 16, 12, 10])[0]
        # South-ish weakness planted via Chakwal/Jhelum chronic share
        w = [b[0] for b in BEHAVIOUR.values()]
        if region in ("Chakwal", "Jhelum"):
            w = [0.28, 0.34, 0.25, 0.13]
        beh = rng.choices(list(BEHAVIOUR), weights=w)[0]
        terms = rng.choices([15, 30, 45], weights=[25, 55, 20])[0]
        limit = rng.choice([600000, 1000000, 1500000, 2000000, 3000000,
                            5000000])
        cid = f"CUST-{i:03d}"
        latent[cid] = beh
        customers.append({
            "customer_id": cid,
            "customer_name": f"{region} {ctype} {i:03d} (SAMPLE)",
            "customer_type": ctype, "region": region,
            "collector": COLLECTORS[region], "terms_days": terms,
            "credit_limit_pkr": limit,
            "opened_year": rng.choice([2019, 2020, 2021, 2022, 2023, 2024,
                                       2025]),
        })
    by_id = {c["customer_id"]: c for c in customers}

    invoices, payments = [], []
    inv_n = pay_n = 0
    day = date(2026, 1, 1)
    while day <= date(2026, 12, 20):
        # weekly ordering rhythm + December peak
        seasonal = 1.35 if day.month == 12 else 1.15 if day.month in (6, 7) else 1.0
        n_today = int(rng.gauss(7.5 * seasonal, 2.2)) if day.weekday() < 6 else rng.randint(0, 2)
        for _ in range(max(0, n_today)):
            cust = rng.choice(customers)
            base = {"General Store": 85000, "Supermarket": 260000,
                    "Pharmacy": 120000, "Hotel / Cafe": 150000,
                    "Institutional": 320000}[cust["customer_type"]]
            amount = int(round(rng.lognormvariate(0, 0.55) * base / 100.0)) * 100
            amount = max(8000, min(amount, 1400000))
            inv_n += 1
            iid = f"INV-{inv_n:05d}"
            due = day + timedelta(days=cust["terms_days"])
            invoices.append({
                "invoice_id": iid, "customer_id": cust["customer_id"],
                "invoice_date": day.isoformat(), "due_date": due.isoformat(),
                "terms_days": cust["terms_days"], "amount_pkr": amount,
                "collector": cust["collector"], "region": cust["region"],
            })
            # payment behaviour
            _, mean_late, sd, p_full, part = BEHAVIOUR[latent[cust["customer_id"]]]
            r = rng.random()
            if r > p_full and rng.random() < 0.25:
                continue  # nothing paid yet (may still be current)
            share = 1.0 if r <= p_full else rng.uniform(*part)
            paid_total = int(round(amount * share / 100.0)) * 100
            # split into 1-3 instalments
            k = 1 if rng.random() < 0.72 else rng.choice([2, 2, 3])
            remaining = paid_total
            first_late = int(rng.gauss(mean_late, sd))
            for j in range(k):
                if j == k - 1:
                    amt = remaining
                else:
                    amt = int(round(remaining * rng.uniform(0.35, 0.65) / 100.0)) * 100
                    remaining -= amt
                if amt <= 0:
                    continue
                pdate = due + timedelta(days=first_late + j * rng.randint(7, 21))
                if pdate < day:
                    pdate = day + timedelta(days=rng.randint(0, 3))
                if pdate > AS_OF:
                    continue  # not yet received at as-of date
                pay_n += 1
                payments.append({
                    "payment_id": f"PAY-{pay_n:05d}", "invoice_id": iid,
                    "customer_id": cust["customer_id"],
                    "payment_date": pdate.isoformat(), "amount_pkr": amt,
                    "method": rng.choices(
                        ["Bank transfer", "Cash", "Cheque", "Mobile wallet"],
                        weights=[46, 30, 16, 8])[0],
                    "collector": cust["collector"],
                })
        day += timedelta(days=1)

    # cap any overpayment created by rounding splits (defensive)
    paid_by_inv = {}
    for p in payments:
        paid_by_inv[p["invoice_id"]] = paid_by_inv.get(p["invoice_id"], 0) + p["amount_pkr"]
    inv_amt = {i["invoice_id"]: i["amount_pkr"] for i in invoices}
    assert all(v <= inv_amt[k] for k, v in paid_by_inv.items())

    for name, rows in [("customers_SAMPLE.csv", customers),
                       ("invoices_SAMPLE.csv", invoices),
                       ("payments_SAMPLE.csv", payments)]:
        with open(RAW / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return {"customers": len(customers), "invoices": len(invoices),
            "payments": len(payments)}


if __name__ == "__main__":
    print(generate())
