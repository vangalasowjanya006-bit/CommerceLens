"""
CommerceLens - End-to-End Validation Script
====================================================

Cross-checks consistency across:
1. Cleaned CSV files (`data/cleaned/`)
2. Python EDA metrics (`reports/eda_summary.json`)
3. RFM & K-Means segmentation output (`reports/rfm_summary.json` & CSV)
4. PostgreSQL tables, analytical views, and SQL query results (when DB is configured)
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import psycopg2

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"


def resolve_db_config() -> dict | None:
    """Return DB_CONFIG if config.py exists, otherwise None."""
    try:
        import sys

        sys.path.insert(0, str(PROJECT_ROOT))
        import config  # type: ignore

        return getattr(config, "DB_CONFIG", None)
    except ImportError:
        return None


def validate_python_artifacts() -> dict:
    """Verify consistency between cleaned CSVs, EDA metrics, and RFM output."""
    eda = json.loads((REPORTS_DIR / "eda_summary.json").read_text(encoding="utf-8"))
    rfm_sum = json.loads((REPORTS_DIR / "rfm_summary.json").read_text(encoding="utf-8"))
    seg_df = pd.read_csv(CLEANED_DIR / "customer_segments_export.csv")

    seg_revenue = round(float(seg_df["Monetary"].sum()), 2)
    eda_revenue = round(float(eda["sales_performance"]["total_revenue_non_canceled"]), 2)
    seg_customers = int(len(seg_df))
    eda_customers = int(eda["customer_behavior"]["unique_active_subscribers"])

    checks = {
        "rfm_vs_eda_customer_count_match": (seg_customers == eda_customers, f"{seg_customers} vs {eda_customers}"),
        "rfm_vs_eda_revenue_match": (abs(seg_revenue - eda_revenue) < 1.0, f"{seg_revenue} vs {eda_revenue}"),
        "rfm_csv_vs_json_count_match": (seg_customers == rfm_sum["total_customers_segmented"], f"{seg_customers} vs {rfm_sum['total_customers_segmented']}"),
        "no_null_segments": (int(seg_df["Customer_Segment"].isna().sum()) == 0, f"nulls={int(seg_df['Customer_Segment'].isna().sum())}"),
    }
    return checks


def validate_postgres(cfg: dict) -> dict:
    """Validate PostgreSQL row counts, views, and KPI parity with Python EDA."""
    eda = json.loads((REPORTS_DIR / "eda_summary.json").read_text(encoding="utf-8"))
    conn = psycopg2.connect(**cfg)
    results = {}
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE order_status <> 'canceled'), COUNT(*) FILTER (WHERE order_status = 'delivered') FROM orders")
            all_ord, non_canc, deliv = cur.fetchone()
            results["pg_total_orders_match"] = (all_ord == eda["sales_performance"]["total_orders_all_statuses"], f"{all_ord}")
            results["pg_non_canceled_orders_match"] = (non_canc == eda["sales_performance"]["total_non_canceled_orders"], f"{non_canc}")
            results["pg_delivered_orders_match"] = (deliv == eda["sales_performance"]["total_delivered_orders"], f"{deliv}")

            cur.execute("SELECT ROUND(SUM(order_revenue), 2) FROM vw_order_facts WHERE order_status <> 'canceled'")
            pg_rev = float(cur.fetchone()[0])
            eda_rev = float(eda["sales_performance"]["total_revenue_non_canceled"])
            results["pg_non_canceled_revenue_match"] = (abs(pg_rev - eda_rev) < 0.05, f"{pg_rev} vs {eda_rev}")

            cur.execute("SELECT COUNT(*) FROM customer_segments")
            pg_seg = int(cur.fetchone()[0])
            results["pg_customer_segments_match"] = (pg_seg == eda["customer_behavior"]["unique_active_subscribers"], f"{pg_seg}")

            cur.execute("SELECT ROUND(AVG(delivery_days)::numeric, 2), ROUND(SUM(CASE WHEN delivery_status = 'late_delivery' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) FROM vw_order_facts WHERE order_status = 'delivered' AND delivery_days IS NOT NULL")
            avg_d, ldr = cur.fetchone()
            results["pg_avg_delivery_days_match"] = (abs(float(avg_d) - eda["delivery_performance"]["avg_delivery_days"]) < 0.05, f"{avg_d}")
            results["pg_ldr_pct_match"] = (abs(float(ldr) - eda["delivery_performance"]["late_delivery_rate_pct"]) < 0.05, f"{ldr}%")
    finally:
        conn.close()
    return results


def main() -> None:
    print("=== CommerceLens Validation Suite ===")
    py_checks = validate_python_artifacts()
    all_passed = True
    for name, (ok, detail) in py_checks.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        all_passed = all_passed and ok

    cfg = resolve_db_config()
    if cfg is None:
        print("\n[SKIP] PostgreSQL checks skipped (CommerceLens/config.py not configured yet).")
    else:
        pg_checks = validate_postgres(cfg)
        for name, (ok, detail) in pg_checks.items():
            print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
            all_passed = all_passed and ok

    if not all_passed:
        raise SystemExit(1)
    print("\nAll executed validation checks PASSED!")


if __name__ == "__main__":
    main()
