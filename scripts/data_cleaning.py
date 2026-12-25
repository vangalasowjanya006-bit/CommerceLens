"""
CommerceLens - Data Inspection, Quality Validation & Cleaning Pipeline
===================================================================

Reads all 8 raw Fecom Inc. CSV datasets from ``data/raw/``, performs
structured quality checks (missing values, duplicates, data types, formatting,
and relational integrity), cleans the tables, and writes PostgreSQL-ready
UTF-8 semicolon-delimited CSVs with ISO date formatting to ``data/cleaned/``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"

DATE_FORMAT = "%Y-%m-%d"
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


def load_raw_csv(filename: str, **kwargs: Any) -> pd.DataFrame:
    """Load a semicolon-delimited raw CSV using UTF-8-SIG encoding."""
    path = RAW_DIR / filename
    return pd.read_csv(path, sep=";", encoding="utf-8-sig", **kwargs)


def strip_object_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading and trailing whitespace on all string/object columns."""
    df = df.copy()
    obj_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in obj_cols:
        df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())
    return df


def format_datetime_col(series: pd.Series, fmt: str) -> pd.Series:
    """Parse a series to datetime and format non-null entries cleanly."""
    parsed = pd.to_datetime(series, errors="coerce")
    return parsed.dt.strftime(fmt).where(parsed.notna(), "")


def clean_geolocations() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean geolocation lookup table: drop empty rows and fix decimal commas."""
    df = load_raw_csv("Fecom Inc Geolocations.csv", dtype=str)
    raw_rows = len(df)
    empty_rows = int(df.isna().all(axis=1).sum())

    df = df.dropna(how="all").copy()
    df = strip_object_columns(df)
    df["Geo_Lat"] = df["Geo_Lat"].str.replace(",", ".", regex=False).astype(float)
    df["Geo_Lon"] = df["Geo_Lon"].str.replace(",", ".", regex=False).astype(float)

    full_dups = int(df.duplicated().sum())
    key_dups = int(df.duplicated(subset=["Geo_Postal_Code", "Geolocation_City"]).sum())

    summary = {
        "raw_rows": raw_rows,
        "empty_rows_removed": empty_rows,
        "cleaned_rows": len(df),
        "full_duplicates": full_dups,
        "key_duplicates_postal_city": key_dups,
        "remaining_nulls": df.isna().sum().to_dict(),
    }
    return df, summary


def clean_customers() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean customer list: remove unlinked subscribers without Customer_Trx_ID."""
    df = load_raw_csv("Fecom Inc Customer List.csv", dtype={"Customer_Postal_Code": str})
    raw_rows = len(df)
    missing_trx = int(df["Customer_Trx_ID"].isna().sum())

    df = df.dropna(subset=["Customer_Trx_ID"]).copy()
    df = strip_object_columns(df)
    df["Subscribe_Date"] = format_datetime_col(df["Subscribe_Date"], DATE_FORMAT)
    df["First_Order_Date"] = format_datetime_col(df["First_Order_Date"], DATE_FORMAT)
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce").astype("Int64")

    summary = {
        "raw_rows": raw_rows,
        "rows_missing_customer_trx_id_removed": missing_trx,
        "cleaned_rows": len(df),
        "unique_subscribers": int(df["Subscriber_ID"].nunique()),
        "pk_duplicates": int(df["Customer_Trx_ID"].duplicated().sum()),
        "age_min": int(df["Age"].min()),
        "age_max": int(df["Age"].max()),
        "remaining_nulls": df.isna().sum().to_dict(),
    }
    return df, summary


def clean_sellers() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean seller directory and validate unique Seller_ID."""
    df = load_raw_csv("Fecom Inc Sellers List.csv", dtype=str)
    raw_rows = len(df)
    df = strip_object_columns(df)

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "pk_duplicates": int(df["Seller_ID"].duplicated().sum()),
        "remaining_nulls": df.isna().sum().to_dict(),
    }
    return df, summary


def clean_products() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean product catalog: standardize missing categories to 'Unknown' and cast dimensions."""
    df = load_raw_csv("Fecom Inc Products.csv")
    raw_rows = len(df)
    missing_cat = int(df["Product_Category_Name"].isna().sum())

    df = strip_object_columns(df)
    df["Product_Category_Name"] = df["Product_Category_Name"].fillna("Unknown")

    int_cols = [
        "Product_Weight_Gr",
        "Product_Length_Cm",
        "Product_Height_Cm",
        "Product_Width_Cm",
    ]
    for col in int_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").round().astype("Int64")

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "missing_categories_filled_unknown": missing_cat,
        "pk_duplicates": int(df["Product_ID"].duplicated().sum()),
        "remaining_nulls": {k: int(v) for k, v in df.isna().sum().items()},
    }
    return df, summary


def clean_orders() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean orders table and standardize all timestamp and date columns to ISO format."""
    df = load_raw_csv("Fecom Inc Orders.csv", dtype=str)
    raw_rows = len(df)
    df = strip_object_columns(df)

    ts_cols = [
        "Order_Purchase_Timestamp",
        "Order_Approved_At",
        "Order_Delivered_Carrier_Date",
        "Order_Delivered_Customer_Date",
    ]
    raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}
    for col in ts_cols:
        df[col] = format_datetime_col(df[col], TIMESTAMP_FORMAT)
    df["Order_Estimated_Delivery_Date"] = format_datetime_col(
        df["Order_Estimated_Delivery_Date"], DATE_FORMAT
    )

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "pk_duplicates": int(df["Order_ID"].duplicated().sum()),
        "customer_trx_id_duplicates": int(df["Customer_Trx_ID"].duplicated().sum()),
        "null_counts_before_formatting": raw_nulls,
    }
    return df, summary


def clean_order_items() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean order line items: validate numeric types, keys, and shipping timestamps."""
    df = load_raw_csv("Fecom Inc Order Items.csv")
    raw_rows = len(df)
    df = strip_object_columns(df)

    df["Order_Item_ID"] = pd.to_numeric(df["Order_Item_ID"], errors="raise").astype(int)
    df["Price"] = pd.to_numeric(df["Price"], errors="raise").round(2)
    df["Freight_Value"] = pd.to_numeric(df["Freight_Value"], errors="raise").round(2)
    df["Shipping_Limit_Date"] = format_datetime_col(df["Shipping_Limit_Date"], TIMESTAMP_FORMAT)

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "pk_duplicates_order_item": int(
            df.duplicated(subset=["Order_ID", "Order_Item_ID"]).sum()
        ),
        "negative_price_count": int((df["Price"] < 0).sum()),
        "negative_freight_count": int((df["Freight_Value"] < 0).sum()),
        "remaining_nulls": df.isna().sum().to_dict(),
    }
    return df, summary


def clean_order_payments() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean order payments: verify numeric types and composite primary key uniqueness."""
    df = load_raw_csv("Fecom Inc Order Payments.csv")
    raw_rows = len(df)
    df = strip_object_columns(df)

    df["Payment_Sequential"] = pd.to_numeric(df["Payment_Sequential"], errors="raise").astype(int)
    df["Payment_Installments"] = pd.to_numeric(df["Payment_Installments"], errors="raise").astype(int)
    df["Payment_Value"] = pd.to_numeric(df["Payment_Value"], errors="raise").round(2)

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "pk_duplicates_order_seq": int(
            df.duplicated(subset=["Order_ID", "Payment_Sequential"]).sum()
        ),
        "negative_payment_count": int((df["Payment_Value"] < 0).sum()),
        "remaining_nulls": df.isna().sum().to_dict(),
    }
    return df, summary


def clean_order_reviews() -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean order reviews: normalize dates and remove embedded newlines in text fields."""
    df = load_raw_csv("Fecom_Inc_Order_Reviews_No_Emojis.csv", dtype=str)
    raw_rows = len(df)
    df = strip_object_columns(df)

    df["Review_Score"] = pd.to_numeric(df["Review_Score"], errors="raise").astype(int)
    df["Review_Creation_Date"] = format_datetime_col(df["Review_Creation_Date"], DATE_FORMAT)
    df["Review_Answer_Timestamp"] = format_datetime_col(
        df["Review_Answer_Timestamp"], TIMESTAMP_FORMAT
    )

    # Collapse embedded newlines inside review comments for clean CSV round-tripping
    for col in ["Review_Comment_Title_En", "Review_Comment_Message_En"]:
        df[col] = df[col].where(
            df[col].isna(),
            df[col].astype(str).str.replace(r"[\r\n]+", " ", regex=True).str.strip(),
        )

    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "full_row_duplicates": int(df.duplicated().sum()),
        "unique_review_ids": int(df["Review_ID"].nunique()),
        "unique_order_ids_reviewed": int(df["Order_ID"].nunique()),
        "score_out_of_range": int((~df["Review_Score"].between(1, 5)).sum()),
        "remaining_nulls": {k: int(v) for k, v in df.isna().sum().items()},
    }
    return df, summary


def validate_referential_integrity(tables: Dict[str, pd.DataFrame]) -> Dict[str, int]:
    """Verify zero orphan foreign-key references across all cleaned tables."""
    geo_keys = set(
        zip(
            tables["geolocations"]["Geo_Postal_Code"],
            tables["geolocations"]["Geolocation_City"].str.lower(),
        )
    )
    cust_geo_keys = set(
        zip(
            tables["customers"]["Customer_Postal_Code"],
            tables["customers"]["Customer_City"].str.lower(),
        )
    )
    sell_geo_keys = set(
        zip(
            tables["sellers"]["Seller_Postal_Code"],
            tables["sellers"]["Seller_City"].str.lower(),
        )
    )

    cust_ids = set(tables["customers"]["Customer_Trx_ID"])
    order_ids = set(tables["orders"]["Order_ID"])
    product_ids = set(tables["products"]["Product_ID"])
    seller_ids = set(tables["sellers"]["Seller_ID"])

    return {
        "orphan_customer_geo": len(cust_geo_keys - geo_keys),
        "orphan_seller_geo": len(sell_geo_keys - geo_keys),
        "orphan_orders_customer": int((~tables["orders"]["Customer_Trx_ID"].isin(cust_ids)).sum()),
        "orphan_items_order": int((~tables["order_items"]["Order_ID"].isin(order_ids)).sum()),
        "orphan_items_product": int((~tables["order_items"]["Product_ID"].isin(product_ids)).sum()),
        "orphan_items_seller": int((~tables["order_items"]["Seller_ID"].isin(seller_ids)).sum()),
        "orphan_payments_order": int((~tables["order_payments"]["Order_ID"].isin(order_ids)).sum()),
        "orphan_reviews_order": int((~tables["order_reviews"]["Order_ID"].isin(order_ids)).sum()),
    }


def main() -> None:
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    cleaners = {
        "geolocations": ("Fecom Inc Geolocations.csv", clean_geolocations),
        "customers": ("Fecom Inc Customer List.csv", clean_customers),
        "sellers": ("Fecom Inc Sellers List.csv", clean_sellers),
        "products": ("Fecom Inc Products.csv", clean_products),
        "orders": ("Fecom Inc Orders.csv", clean_orders),
        "order_items": ("Fecom Inc Order Items.csv", clean_order_items),
        "order_payments": ("Fecom Inc Order Payments.csv", clean_order_payments),
        "order_reviews": ("Fecom_Inc_Order_Reviews_No_Emojis.csv", clean_order_reviews),
    }

    tables: Dict[str, pd.DataFrame] = {}
    report: Dict[str, Any] = {"tables": {}}

    print("=== CommerceLens Data Cleaning Pipeline ===")
    for name, (filename, fn) in cleaners.items():
        df, summary = fn()
        tables[name] = df
        report["tables"][name] = summary
        out_path = CLEANED_DIR / filename
        df.to_csv(out_path, sep=";", index=False, encoding="utf-8")
        print(
            f"[OK] {name:<15} | raw={summary['raw_rows']:>9,} -> cleaned={summary['cleaned_rows']:>7,} | saved -> {out_path.name}"
        )

    integrity = validate_referential_integrity(tables)
    report["referential_integrity"] = integrity
    print("\n=== Referential Integrity Check ===")
    for check, orphans in integrity.items():
        status = "PASS" if orphans == 0 else f"FAIL ({orphans})"
        print(f"  {check:<25}: {status}")

    report_path = REPORTS_DIR / "data_cleaning_summary.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nSaved cleaning summary to {report_path}")


if __name__ == "__main__":
    main()
