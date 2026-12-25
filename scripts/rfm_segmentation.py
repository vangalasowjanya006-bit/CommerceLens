"""
CommerceLens - RFM Analysis & K-Means Customer Segmentation
==========================================================

Computes customer-level Recency, Frequency, and Monetary (RFM) metrics across
all non-canceled orders, isolates top 0.5% Monetary VIP outliers, evaluates
K-Means cluster counts (k = 2..8) using Elbow Inertia and Silhouette Score,
interprets segments programmatically from cluster centroids, generates charts,
and exports ``data/cleaned/customer_segments_export.csv``.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.dpi": 130, "axes.titlesize": 13, "axes.labelsize": 10})

SEGMENT_COLORS = {
    "VIP Spenders": "#1B9E77",
    "Loyal Repeat Buyers": "#E6AB02",
    "Recent High Spenders": "#386CB0",
    "Recent Low Spenders": "#7FC97F",
    "At-Risk High Spenders": "#BEAED4",
    "Dormant Low Spenders": "#FDC086",
}


def load_rfm_transactions(from_postgres: bool = False) -> pd.DataFrame:
    """Load non-canceled order transactions with Subscriber_ID and payment total."""
    if from_postgres:
        from sqlalchemy import create_engine
        import sys

        sys.path.insert(0, str(PROJECT_ROOT))
        import config  # type: ignore

        cfg = config.DB_CONFIG
        engine = create_engine(
            f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}@"
            f"{cfg['host']}:{cfg['port']}/{cfg['dbname']}"
        )
        query = """
        SELECT
            cl.subscriber_id AS "Subscriber_ID",
            o.order_id AS "Order_ID",
            o.order_purchase_timestamp::date AS order_date,
            COALESCE(SUM(op.payment_value), 0)::float AS monetary
        FROM customer_list cl
        JOIN orders o ON o.customer_trx_id = cl.customer_trx_id
        LEFT JOIN order_payments op ON op.order_id = o.order_id
        WHERE o.order_status <> 'canceled'
        GROUP BY cl.subscriber_id, o.order_id, o.order_purchase_timestamp::date
        """
        df = pd.read_sql(query, engine)
        df["order_date"] = pd.to_datetime(df["order_date"])
        return df

    customers = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Customer List.csv",
        sep=";",
        usecols=["Customer_Trx_ID", "Subscriber_ID"],
    )
    orders = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Orders.csv",
        sep=";",
        usecols=["Order_ID", "Customer_Trx_ID", "Order_Status", "Order_Purchase_Timestamp"],
        parse_dates=["Order_Purchase_Timestamp"],
    )
    payments = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Order Payments.csv",
        sep=";",
        usecols=["Order_ID", "Payment_Value"],
    )

    valid_orders = orders[orders["Order_Status"] != "canceled"].copy()
    valid_orders["order_date"] = valid_orders["Order_Purchase_Timestamp"].dt.normalize()
    order_pay = payments.groupby("Order_ID", as_index=False)["Payment_Value"].sum()

    df = (
        valid_orders[["Order_ID", "Customer_Trx_ID", "order_date"]]
        .merge(customers, on="Customer_Trx_ID", how="inner")
        .merge(order_pay, on="Order_ID", how="left")
    )
    df["monetary"] = df["Payment_Value"].fillna(0.0)
    return df[["Subscriber_ID", "Order_ID", "order_date", "monetary"]]


def compute_rfm_table(transactions: pd.DataFrame) -> tuple[pd.DataFrame, pd.Timestamp]:
    """Aggregate transactions to Subscriber_ID-level Recency, Frequency, Monetary."""
    reference_date = transactions["order_date"].max() + pd.Timedelta(days=1)
    rfm = (
        transactions.groupby("Subscriber_ID", as_index=False)
        .agg(
            last_order=("order_date", "max"),
            Frequency=("Order_ID", "nunique"),
            Monetary=("monetary", "sum"),
        )
    )
    rfm["Recency"] = (reference_date - rfm["last_order"]).dt.days
    rfm["Monetary"] = rfm["Monetary"].round(2)
    return rfm[["Subscriber_ID", "Recency", "Frequency", "Monetary"]], reference_date


def evaluate_k_range(rfm_scaled: np.ndarray, k_values: range) -> pd.DataFrame:
    """Compute Elbow inertia and sampled Silhouette score for candidate k values."""
    rows = []
    for k in k_values:
        km = KMeans(n_clusters=k, init="k-means++", random_state=42, n_init=10)
        labels = km.fit_predict(rfm_scaled)
        sil = silhouette_score(rfm_scaled, labels, sample_size=min(10000, len(rfm_scaled)), random_state=42)
        print(f"  Evaluated k={k}: inertia={km.inertia_:,.1f}, silhouette={sil:.4f}", flush=True)
        rows.append({"k": k, "inertia": round(float(km.inertia_), 2), "silhouette_score": round(float(sil), 4)})
    return pd.DataFrame(rows)


def name_clusters_from_centroids(rfm_main: pd.DataFrame) -> dict[int, str]:
    """Assign interpretable business names dynamically from cluster RFM averages."""
    summary = rfm_main.groupby("cluster_id")[["Recency", "Frequency", "Monetary"]].mean()
    mapping: dict[int, str] = {}

    # 1. Identify repeat-buyer cluster (highest mean Frequency > 1.25)
    loyal_candidates = summary[summary["Frequency"] > 1.25]
    if not loyal_candidates.empty:
        loyal_id = int(loyal_candidates["Frequency"].idxmax())
        mapping[loyal_id] = "Loyal Repeat Buyers"
        remaining = summary.drop(index=loyal_id)
    else:
        remaining = summary.copy()

    # 2. Split remaining clusters along Recency (Recent vs At-Risk/Dormant) and Monetary (High vs Low)
    recency_med = remaining["Recency"].median()
    monetary_med = remaining["Monetary"].median()

    # Deterministic assignment for 4 remaining clusters (k=5 total)
    if len(remaining) == 4:
        rec_sorted = remaining.sort_values("Recency")
        recent_two = rec_sorted.iloc[:2]
        inactive_two = rec_sorted.iloc[2:]

        recent_high = int(recent_two["Monetary"].idxmax())
        recent_low = int(recent_two["Monetary"].idxmin())
        inactive_high = int(inactive_two["Monetary"].idxmax())
        inactive_low = int(inactive_two["Monetary"].idxmin())

        mapping[recent_high] = "Recent High Spenders"
        mapping[recent_low] = "Recent Low Spenders"
        mapping[inactive_high] = "At-Risk High Spenders"
        mapping[inactive_low] = "Dormant Low Spenders"
    else:
        for cid, row in remaining.iterrows():
            rec_label = "Recent" if row["Recency"] <= recency_med else "At-Risk"
            mon_label = "High Spenders" if row["Monetary"] >= monetary_med else "Low Spenders"
            mapping[int(cid)] = f"{rec_label} {mon_label}"

    return mapping


def plot_elbow_and_silhouette(eval_df: pd.DataFrame, chosen_k: int) -> None:
    """Save side-by-side Elbow and Silhouette validation plots."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))

    axes[0].plot(eval_df["k"], eval_df["inertia"], marker="o", color="#386CB0", linewidth=2)
    axes[0].axvline(chosen_k, color="#D95F02", linestyle="--", label=f"Chosen k = {chosen_k}")
    axes[0].set_title("Elbow Method (Inertia vs. Number of Clusters)")
    axes[0].set_xlabel("Number of Clusters (k)")
    axes[0].set_ylabel("Inertia (Within-Cluster SSE)")
    axes[0].legend()

    axes[1].plot(eval_df["k"], eval_df["silhouette_score"], marker="o", color="#1B9E77", linewidth=2)
    axes[1].axvline(chosen_k, color="#D95F02", linestyle="--", label=f"Chosen k = {chosen_k}")
    axes[1].set_title("Silhouette Score (Sampled n=10,000)")
    axes[1].set_xlabel("Number of Clusters (k)")
    axes[1].set_ylabel("Silhouette Score")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "07_rfm_elbow_silhouette.png")
    plt.close(fig)


def plot_segments(rfm_final: pd.DataFrame) -> None:
    """Generate customer segment scatter plot and customer/revenue share chart."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for seg, color in SEGMENT_COLORS.items():
        sub = rfm_final[rfm_final["Customer_Segment"] == seg]
        if sub.empty:
            continue
        ax.scatter(
            sub["Recency"],
            sub["Monetary"].clip(lower=1),
            s=sub["Frequency"] * 18,
            c=color,
            label=f"{seg} ({len(sub):,})",
            alpha=0.6,
            edgecolors="white",
            linewidth=0.4,
        )
    ax.set_yscale("log")
    ax.set_title("RFM Customer Segments (Recency vs. Monetary Value)")
    ax.set_xlabel("Recency (Days Since Last Order)")
    ax.set_ylabel("Monetary Value (€, Log Scale)")
    ax.legend(title="Customer Segment", loc="center left", bbox_to_anchor=(1, 0.5))
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "08_rfm_segments_scatter.png")
    plt.close(fig)

    # Customer share vs Revenue share bar chart
    prof = (
        rfm_final.groupby("Customer_Segment", as_index=False)
        .agg(customers=("Subscriber_ID", "count"), revenue=("Monetary", "sum"))
        .sort_values("revenue", ascending=False)
    )
    prof["Customer Share %"] = prof["customers"] / prof["customers"].sum() * 100
    prof["Revenue Share %"] = prof["revenue"] / prof["revenue"].sum() * 100

    melted = prof.melt(
        id_vars="Customer_Segment",
        value_vars=["Customer Share %", "Revenue Share %"],
        var_name="Metric",
        value_name="Percentage",
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=melted, y="Customer_Segment", x="Percentage", hue="Metric", ax=ax, palette=["#386CB0", "#E6AB02"])
    ax.set_title("Customer Base Share vs. Revenue Share by RFM Segment")
    ax.set_xlabel("Share (%)")
    ax.set_ylabel("Customer Segment")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "09_rfm_segment_profiles.png")
    plt.close(fig)


def run_segmentation(from_postgres: bool = False, chosen_k: int = 5) -> dict:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    transactions = load_rfm_transactions(from_postgres=from_postgres)
    rfm, reference_date = compute_rfm_table(transactions)

    # Isolate top 0.5% Monetary spenders as VIPs before clustering
    vip_threshold = float(rfm["Monetary"].quantile(0.995))
    vip_df = rfm[rfm["Monetary"] > vip_threshold].copy()
    main_df = rfm[rfm["Monetary"] <= vip_threshold].copy()

    main_df["Frequency_log"] = np.log1p(main_df["Frequency"])
    main_df["Monetary_log"] = np.log1p(main_df["Monetary"])

    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(main_df[["Recency", "Frequency_log", "Monetary_log"]])

    eval_df = evaluate_k_range(rfm_scaled, range(2, 9))
    plot_elbow_and_silhouette(eval_df, chosen_k=chosen_k)

    kmeans = KMeans(n_clusters=chosen_k, init="k-means++", random_state=42, n_init=15)
    main_df["cluster_id"] = kmeans.fit_predict(rfm_scaled)

    cluster_name_map = name_clusters_from_centroids(main_df)
    main_df["Customer_Segment"] = main_df["cluster_id"].map(cluster_name_map)
    main_df["Cluster_Label"] = main_df["cluster_id"].astype(str)

    vip_df["Customer_Segment"] = "VIP Spenders"
    vip_df["Cluster_Label"] = "VIP"

    rfm_final = pd.concat(
        [
            main_df[["Subscriber_ID", "Customer_Segment", "Recency", "Frequency", "Monetary", "Cluster_Label"]],
            vip_df[["Subscriber_ID", "Customer_Segment", "Recency", "Frequency", "Monetary", "Cluster_Label"]],
        ],
        ignore_index=True,
    )

    plot_segments(rfm_final)

    export_path = CLEANED_DIR / "customer_segments_export.csv"
    rfm_final.to_csv(export_path, index=False, encoding="utf-8")

    segment_profiles = (
        rfm_final.groupby("Customer_Segment")
        .agg(
            customers=("Subscriber_ID", "count"),
            avg_recency=("Recency", "mean"),
            avg_frequency=("Frequency", "mean"),
            avg_monetary=("Monetary", "mean"),
            total_revenue=("Monetary", "sum"),
        )
        .round(2)
    )
    segment_profiles["customer_pct"] = (
        segment_profiles["customers"] / len(rfm_final) * 100
    ).round(2)
    segment_profiles["revenue_pct"] = (
        segment_profiles["total_revenue"] / segment_profiles["total_revenue"].sum() * 100
    ).round(2)
    segment_profiles = segment_profiles.sort_values("total_revenue", ascending=False)

    summary = {
        "reference_date": reference_date.strftime("%Y-%m-%d"),
        "total_customers_segmented": int(len(rfm_final)),
        "vip_threshold_monetary_99_5_pct": round(vip_threshold, 2),
        "chosen_k": chosen_k,
        "k_evaluation": eval_df.to_dict(orient="records"),
        "segment_profiles": segment_profiles.reset_index().to_dict(orient="records"),
    }

    (REPORTS_DIR / "rfm_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("=== CommerceLens RFM & K-Means Segmentation Summary ===")
    print(f"Reference Date: {summary['reference_date']} | Total Customers: {summary['total_customers_segmented']:,}")
    print(f"VIP Threshold (99.5th pct): €{summary['vip_threshold_monetary_99_5_pct']:.2f}\n")
    print("K Evaluation:")
    print(eval_df.to_string(index=False))
    print("\nSegment Profiles:")
    print(segment_profiles.to_string())
    print(f"\nExported segments to {export_path}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CommerceLens RFM & K-Means Segmentation")
    parser.add_argument("--from-postgres", action="store_true", help="Load RFM input data from PostgreSQL")
    parser.add_argument("--k", type=int, default=5, help="Number of K-Means clusters for non-VIP customers")
    args = parser.parse_args()
    run_segmentation(from_postgres=args.from_postgres, chosen_k=args.k)
