"""
CommerceLens - Exploratory Data Analysis (EDA)
=============================================

Generates summary statistics and publication-ready Matplotlib/Seaborn charts
from the cleaned datasets across all four CommerceLens analytical pillars:
1. Sales Performance Analysis
2. Customer Behavior Analysis
3. Product & Seller Performance Analysis
4. Delivery Performance Analysis
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 130, "axes.titlesize": 13, "axes.labelsize": 10})


def load_cleaned_tables() -> dict[str, pd.DataFrame]:
    """Load cleaned CSV datasets with proper date parsing."""
    customers = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Customer List.csv",
        sep=";",
        parse_dates=["Subscribe_Date", "First_Order_Date"],
    )
    orders = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Orders.csv",
        sep=";",
        parse_dates=[
            "Order_Purchase_Timestamp",
            "Order_Approved_At",
            "Order_Delivered_Carrier_Date",
            "Order_Delivered_Customer_Date",
            "Order_Estimated_Delivery_Date",
        ],
    )
    order_items = pd.read_csv(
        CLEANED_DIR / "Fecom Inc Order Items.csv",
        sep=";",
        parse_dates=["Shipping_Limit_Date"],
    )
    payments = pd.read_csv(CLEANED_DIR / "Fecom Inc Order Payments.csv", sep=";")
    products = pd.read_csv(CLEANED_DIR / "Fecom Inc Products.csv", sep=";")
    sellers = pd.read_csv(CLEANED_DIR / "Fecom Inc Sellers List.csv", sep=";")
    reviews = pd.read_csv(
        CLEANED_DIR / "Fecom_Inc_Order_Reviews_No_Emojis.csv",
        sep=";",
        parse_dates=["Review_Creation_Date", "Review_Answer_Timestamp"],
    )
    return {
        "customers": customers,
        "orders": orders,
        "order_items": order_items,
        "payments": payments,
        "products": products,
        "sellers": sellers,
        "reviews": reviews,
    }


def analyze_sales(orders: pd.DataFrame, payments: pd.DataFrame, customers: pd.DataFrame) -> dict:
    """Analyze monthly revenue, order volume, AOV, and payment methods."""
    order_pay = payments.groupby("Order_ID", as_index=False)["Payment_Value"].sum()
    df = orders.merge(order_pay, on="Order_ID", how="left").merge(
        customers[["Customer_Trx_ID", "Subscriber_ID", "Customer_Country"]],
        on="Customer_Trx_ID",
        how="left",
    )
    df["Payment_Value"] = df["Payment_Value"].fillna(0.0)
    valid = df[df["Order_Status"] != "canceled"].copy()
    delivered = df[df["Order_Status"] == "delivered"].copy()

    # Monthly trend (focus on active window 2023-01 to 2024-08, plus full totals)
    valid["YearMonth"] = valid["Order_Purchase_Timestamp"].dt.to_period("M").astype(str)
    monthly = (
        valid.groupby("YearMonth")
        .agg(orders=("Order_ID", "count"), revenue=("Payment_Value", "sum"))
        .reset_index()
        .sort_values("YearMonth")
    )
    monthly_active = monthly[(monthly["YearMonth"] >= "2023-01") & (monthly["YearMonth"] <= "2024-08")]

    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax1.bar(monthly_active["YearMonth"], monthly_active["revenue"] / 1e6, color="#4C72B0", alpha=0.85, label="Revenue (€M)")
    ax1.set_ylabel("Revenue (€ Millions)", color="#4C72B0")
    ax1.tick_params(axis="x", rotation=45)
    ax1.set_title("Monthly Revenue & Order Volume (Jan 2023 – Aug 2024, Non-Canceled Orders)")

    ax2 = ax1.twinx()
    ax2.plot(monthly_active["YearMonth"], monthly_active["orders"], color="#DD8452", marker="o", linewidth=2, label="Orders")
    ax2.set_ylabel("Order Count", color="#DD8452")
    ax2.grid(False)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "01_monthly_revenue_orders.png")
    plt.close(fig)

    # Payment type breakdown
    pay_summary = (
        payments.groupby("Payment_Type", as_index=False)["Payment_Value"]
        .agg(["count", "sum"])
        .sort_values("sum", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=pay_summary, x="Payment_Type", y="sum", hue="Payment_Type", legend=False, ax=ax, palette="Blues_d")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x/1e6:.1f}M"))
    ax.set_title("Total Payment Value by Payment Type")
    ax.set_xlabel("Payment Method")
    ax.set_ylabel("Total Revenue (€)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "02_revenue_by_payment_type.png")
    plt.close(fig)

    return {
        "total_orders_all_statuses": int(len(df)),
        "total_non_canceled_orders": int(len(valid)),
        "total_delivered_orders": int(len(delivered)),
        "total_canceled_orders": int((df["Order_Status"] == "canceled").sum()),
        "total_revenue_non_canceled": round(float(valid["Payment_Value"].sum()), 2),
        "total_revenue_delivered": round(float(delivered["Payment_Value"].sum()), 2),
        "aov_non_canceled": round(float(valid["Payment_Value"].mean()), 2),
        "aov_delivered": round(float(delivered["Payment_Value"].mean()), 2),
        "peak_month": str(monthly.loc[monthly["revenue"].idxmax(), "YearMonth"]),
        "peak_month_revenue": round(float(monthly["revenue"].max()), 2),
    }


def analyze_customers(orders: pd.DataFrame, payments: pd.DataFrame, customers: pd.DataFrame) -> dict:
    """Analyze customer geography, demographics, and repeat purchase rate."""
    order_pay = payments.groupby("Order_ID", as_index=False)["Payment_Value"].sum()
    valid = (
        orders[orders["Order_Status"] != "canceled"]
        .merge(order_pay, on="Order_ID", how="left")
        .merge(customers, on="Customer_Trx_ID", how="left")
    )
    valid["Payment_Value"] = valid["Payment_Value"].fillna(0.0)

    orders_per_sub = valid.groupby("Subscriber_ID")["Order_ID"].nunique()
    repeat_buyers = int((orders_per_sub > 1).sum())
    total_buyers = int(len(orders_per_sub))

    # Top countries by customer revenue
    country_rev = (
        valid.groupby("Customer_Country", as_index=False)
        .agg(revenue=("Payment_Value", "sum"), orders=("Order_ID", "count"))
        .sort_values("revenue", ascending=False)
        .head(10)
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=country_rev, y="Customer_Country", x="revenue", hue="Customer_Country", legend=False, ax=ax, palette="viridis")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x/1e6:.1f}M"))
    ax.set_title("Top 10 Customer Countries by Revenue")
    ax.set_xlabel("Total Revenue (€)")
    ax.set_ylabel("Customer Country")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "03_top_customer_countries.png")
    plt.close(fig)

    # Customer age distribution
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.histplot(customers["Age"].dropna(), bins=28, kde=True, color="#4C72B0", ax=ax)
    ax.set_title("Customer Age Distribution")
    ax.set_xlabel("Age")
    ax.set_ylabel("Number of Orders / Transactions")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "04_customer_age_distribution.png")
    plt.close(fig)

    return {
        "unique_active_subscribers": total_buyers,
        "repeat_buyers_count": repeat_buyers,
        "repeat_buyer_pct": round(repeat_buyers / total_buyers * 100, 2),
        "avg_orders_per_customer": round(float(orders_per_sub.mean()), 4),
        "top_country": str(country_rev.iloc[0]["Customer_Country"]),
        "top_country_revenue": round(float(country_rev.iloc[0]["revenue"]), 2),
        "median_customer_age": float(customers["Age"].median()),
    }


def analyze_products_and_sellers(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    sellers: pd.DataFrame,
) -> dict:
    """Analyze top product categories and seller concentration."""
    valid_orders = orders[orders["Order_Status"] != "canceled"][["Order_ID"]]
    items = (
        order_items.merge(valid_orders, on="Order_ID", how="inner")
        .merge(products[["Product_ID", "Product_Category_Name"]], on="Product_ID", how="left")
        .merge(sellers[["Seller_ID", "Seller_Name", "Seller_Country"]], on="Seller_ID", how="left")
    )

    cat_perf = (
        items.groupby("Product_Category_Name", as_index=False)
        .agg(item_revenue=("Price", "sum"), units_sold=("Order_Item_ID", "count"))
        .sort_values("item_revenue", ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(data=cat_perf.head(12), y="Product_Category_Name", x="item_revenue", hue="Product_Category_Name", legend=False, ax=ax, palette="crest")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x/1e6:.2f}M"))
    ax.set_title("Top 12 Product Categories by Item Sales Revenue")
    ax.set_xlabel("Item Sales Revenue (€)")
    ax.set_ylabel("Product Category")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "05_top_product_categories.png")
    plt.close(fig)

    seller_perf = (
        items.groupby(["Seller_ID", "Seller_Name", "Seller_Country"], as_index=False)
        .agg(item_revenue=("Price", "sum"), units_sold=("Order_Item_ID", "count"))
        .sort_values("item_revenue", ascending=False)
    )

    return {
        "total_categories": int(products["Product_Category_Name"].nunique()),
        "total_items_sold_non_canceled": int(len(items)),
        "total_item_price_revenue": round(float(items["Price"].sum()), 2),
        "total_freight_revenue": round(float(items["Freight_Value"].sum()), 2),
        "top_category": str(cat_perf.iloc[0]["Product_Category_Name"]),
        "top_category_revenue": round(float(cat_perf.iloc[0]["item_revenue"]), 2),
        "active_sellers_count": int(items["Seller_ID"].nunique()),
        "top_seller_name": str(seller_perf.iloc[0]["Seller_Name"]),
        "top_seller_revenue": round(float(seller_perf.iloc[0]["item_revenue"]), 2),
    }


def analyze_delivery(orders: pd.DataFrame, reviews: pd.DataFrame) -> dict:
    """Analyze delivery duration, late delivery rate, and impact on review scores."""
    delivered = orders[
        (orders["Order_Status"] == "delivered") & orders["Order_Delivered_Customer_Date"].notna()
    ].copy()
    delivered["delivery_days"] = (
        delivered["Order_Delivered_Customer_Date"].dt.normalize()
        - delivered["Order_Purchase_Timestamp"].dt.normalize()
    ).dt.days
    delivered["is_late"] = (
        delivered["Order_Delivered_Customer_Date"].dt.normalize()
        > delivered["Order_Estimated_Delivery_Date"].dt.normalize()
    )

    latest_reviews = (
        reviews.sort_values("Review_Creation_Date")
        .groupby("Order_ID", as_index=False)
        .last()[["Order_ID", "Review_Score"]]
    )
    delivered_rev = delivered.merge(latest_reviews, on="Order_ID", how="left")
    delivered_rev["Delivery_Status"] = np.where(delivered_rev["is_late"], "Late Delivery", "On Time")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.histplot(delivered[delivered["delivery_days"] <= 45]["delivery_days"], bins=45, color="#4C72B0", ax=axes[0])
    axes[0].axvline(delivered["delivery_days"].median(), color="red", linestyle="--", label=f"Median: {delivered['delivery_days'].median():.0f}d")
    axes[0].set_title("Delivery Time Distribution (<= 45 Days)")
    axes[0].set_xlabel("Delivery Days")
    axes[0].set_ylabel("Number of Orders")
    axes[0].legend()

    rev_by_status = (
        delivered_rev.groupby("Delivery_Status", as_index=False)["Review_Score"]
        .mean()
        .sort_values("Review_Score", ascending=False)
    )
    sns.barplot(data=rev_by_status, x="Delivery_Status", y="Review_Score", hue="Delivery_Status", legend=False, ax=axes[1], palette=["#55A868", "#C44E52"])
    axes[1].set_ylim(0, 5)
    axes[1].set_title("Average Review Score: On-Time vs Late Delivery")
    axes[1].set_xlabel("Delivery Status")
    axes[1].set_ylabel("Average Review Score (1–5)")
    for p in axes[1].patches:
        axes[1].annotate(f"{p.get_height():.2f}", (p.get_x() + p.get_width() / 2, p.get_height() + 0.1), ha="center")

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "06_delivery_and_review_impact.png")
    plt.close(fig)

    late_count = int(delivered["is_late"].sum())
    total_deliv = int(len(delivered))
    return {
        "delivered_orders_with_dates": total_deliv,
        "avg_delivery_days": round(float(delivered["delivery_days"].mean()), 2),
        "median_delivery_days": round(float(delivered["delivery_days"].median()), 2),
        "late_deliveries": late_count,
        "late_delivery_rate_pct": round(late_count / total_deliv * 100, 2),
        "on_time_delivery_rate_pct": round((total_deliv - late_count) / total_deliv * 100, 2),
        "avg_review_on_time": round(float(delivered_rev.loc[~delivered_rev["is_late"], "Review_Score"].mean()), 2),
        "avg_review_late": round(float(delivered_rev.loc[delivered_rev["is_late"], "Review_Score"].mean()), 2),
    }


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    tables = load_cleaned_tables()

    summary = {
        "sales_performance": analyze_sales(tables["orders"], tables["payments"], tables["customers"]),
        "customer_behavior": analyze_customers(tables["orders"], tables["payments"], tables["customers"]),
        "product_and_seller_performance": analyze_products_and_sellers(
            tables["orders"], tables["order_items"], tables["products"], tables["sellers"]
        ),
        "delivery_performance": analyze_delivery(tables["orders"], tables["reviews"]),
    }

    out_json = REPORTS_DIR / "eda_summary.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("=== CommerceLens EDA Summary ===")
    print(json.dumps(summary, indent=2))
    print(f"\nCharts saved to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
