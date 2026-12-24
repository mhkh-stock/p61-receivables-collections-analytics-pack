"""Rebuild everything deterministically, then verify (P61 SAMPLE).
Order mirrors P60: data -> metrics -> DQ -> charts -> workbook -> report
-> checks -> record check count -> rebuild workbook/report -> checks."""
import json
from pathlib import Path

import build_report
import build_workbook
import charts
import checks
import data_quality
import generate_data
import metrics

ROOT = Path(__file__).resolve().parent.parent


def main():
    print("data:", generate_data.generate(), flush=True)
    metrics.build()
    dq = data_quality.run()
    print(f"data quality: {int(dq['passed'].sum())}/{len(dq)} rules pass",
          flush=True)
    print("charts:", charts.build(), flush=True)
    print("workbook:", build_workbook.build().name, flush=True)
    print("report:", build_report.build().name, flush=True)
    passed, total, failures = checks.run_checks()
    print(f"checks: {passed}/{total}")
    for f in failures:
        print("FAIL:", f)
    if failures:
        raise SystemExit(1)
    sp = ROOT / "outputs/receivables_summary_SAMPLE.json"
    summary = json.loads(sp.read_text())
    summary["verification_checks"] = total  # count-check is included
    sp.write_text(json.dumps(summary, indent=2) + "\n")
    build_workbook.build()
    build_report.build()
    passed, total, failures = checks.run_checks()
    print(f"final checks: {passed}/{total}")
    for f in failures:
        print("FAIL:", f)
    if failures:
        raise SystemExit(1)
    s = summary
    print(f"PASS {passed}/{total} checks | invoices {s['invoices']} "
          f"outstanding PKR {s['outstanding_pkr']:,} "
          f"DSO {s['dso_period_days']:.2f}d "
          f"cash-at-risk PKR {s['cash_at_risk_after_90d_pkr']:,}")


if __name__ == "__main__":
    main()
