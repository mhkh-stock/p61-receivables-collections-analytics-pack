"""Charts (P61 SAMPLE). All titles carry SAMPLE."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
plt.rcParams.update({"figure.dpi": 130, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})


def _save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name)
    plt.close(fig)
    return name


def build():
    s = json.loads((OUT / "receivables_summary_SAMPLE.json").read_text())
    names = []
    ageing = pd.read_csv(OUT / "ageing_buckets_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    colors = ["#2e7d5b", "#e0b341", "#e07b39", "#c0392b", "#7b241c"]
    ax.bar(ageing["ageing_bucket"], ageing["outstanding_pkr"] / 1e6,
           color=colors)
    for x, v, p in zip(ageing["ageing_bucket"],
                       ageing["outstanding_pkr"] / 1e6,
                       ageing["share_of_outstanding_pct"]):
        ax.text(x, v, f"{v:,.1f}m\n{p:.1f}%", ha="center", va="bottom",
                fontsize=9)
    ax.set_ylabel("Outstanding (PKR million)")
    ax.set_xlabel("Ageing bucket — days past due date at 24 Dec 2026")
    ax.set_title("Receivables ageing (SAMPLE) — outstanding by bucket")
    ax.set_ylim(0, max(ageing["outstanding_pkr"] / 1e6) * 1.22)
    names.append(_save(fig, "ageing_buckets_SAMPLE.png"))

    monthly = pd.read_csv(OUT / "monthly_billed_collected_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    x = range(len(monthly))
    ax.bar([i - 0.2 for i in x], monthly["billed_pkr"] / 1e6, 0.4,
           label="Billed", color="#31597f")
    ax.bar([i + 0.2 for i in x], monthly["collected_pkr"] / 1e6, 0.4,
           label="Collected", color="#2e7d5b")
    ax.set_xticks(list(x), [m[2:] for m in monthly["month"]], rotation=45)
    ax.set_ylabel("PKR million"); ax.legend(frameon=False)
    ax.set_title("Monthly billed vs collected, 2026 (SAMPLE)")
    names.append(_save(fig, "monthly_billed_collected_SAMPLE.png"))

    seg = pd.read_csv(OUT / "payment_segments_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.barh(seg["segment"], seg["collection_rate_pct"],
            color=["#2e7d5b", "#5b8c5a", "#e0b341", "#c0392b"])
    for y, v, n in zip(seg["segment"], seg["collection_rate_pct"],
                       seg["customers"]):
        ax.text(v + 1, y, f"{v:.1f}%  ({n} customers)", va="center")
    ax.set_xlim(0, 118); ax.set_xlabel("Collection rate (% of billed)")
    ax.set_title("Payment-behaviour segments (SAMPLE)")
    names.append(_save(fig, "payment_segments_SAMPLE.png"))

    fc = pd.read_csv(OUT / "cash_forecast_SAMPLE.csv")
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    horizons = [30, 60, 90]
    exp = [s[f"expected_collections_{h}d_pkr"] / 1e6 for h in horizons]
    risk = [s["outstanding_pkr"] / 1e6 - e for e in exp]
    ax.bar([f"Next {h} days" for h in horizons], exp,
           label="Expected collected (assumption-based)", color="#2e7d5b")
    ax.bar([f"Next {h} days" for h in horizons], risk, bottom=exp,
           label="Still outstanding / at risk", color="#c9c9c9")
    for i, e in enumerate(exp):
        ax.text(i, e / 2, f"PKR {e:,.1f}m", ha="center", color="white")
    ax.set_ylabel("PKR million"); ax.legend(frameon=False, fontsize=9)
    ax.set_title("Cash-at-risk forecast — stated recovery assumptions (SAMPLE)")
    names.append(_save(fig, "cash_forecast_SAMPLE.png"))
    return names


if __name__ == "__main__":
    print(build())
