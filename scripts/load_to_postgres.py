"""
CommerceLens - PostgreSQL Database Setup & ETL Loader
====================================================

Creates the ``commercelens`` database (if missing), builds the relational schema,
loads all 8 cleaned CSVs from ``data/cleaned/`` using PostgreSQL COPY, applies
3NF geolocation normalization, validates referential integrity, and creates the
Power BI analytical views.

Credentials can be provided via environment variables (PGHOST, PGPORT,
PGDATABASE, PGUSER, PGPASSWORD), a local ``config.py`` file, or CLI flags.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Dict

import psycopg2
from psycopg2 import sql

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
SQL_DIR = PROJECT_ROOT / "sql"

CSV_TABLE_MAP: Dict[str, str] = {
    "geolocations": "Fecom Inc Geolocations.csv",
    "customer_list": "Fecom Inc Customer List.csv",
    "sellers_list": "Fecom Inc Sellers List.csv",
    "products": "Fecom Inc Products.csv",
    "orders": "Fecom Inc Orders.csv",
    "order_items": "Fecom Inc Order Items.csv",
    "order_payments": "Fecom Inc Order Payments.csv",
    "order_reviews": "Fecom_Inc_Order_Reviews_No_Emojis.csv",
}


def resolve_db_config(args: argparse.Namespace) -> dict:
    """Resolve PostgreSQL connection settings from CLI args, config.py, or env."""
    cfg = {
        "host": os.environ.get("PGHOST", "localhost"),
        "port": int(os.environ.get("PGPORT", "5432")),
        "dbname": os.environ.get("PGDATABASE", "commercelens"),
        "user": os.environ.get("PGUSER", "postgres"),
        "password": os.environ.get("PGPASSWORD", ""),
    }
    try:
        import sys
        sys.path.insert(0, str(PROJECT_ROOT))
        import config  # type: ignore

        if hasattr(config, "DB_CONFIG"):
            cfg.update(config.DB_CONFIG)
    except ImportError:
        pass

    for key in ("host", "port", "dbname", "user", "password"):
        val = getattr(args, key, None)
        if val is not None:
            cfg[key] = val
    return cfg


def ensure_database_exists(cfg: dict) -> None:
    """Create the target database if it does not already exist."""
    maint_cfg = {**cfg, "dbname": "postgres"}
    conn = psycopg2.connect(**maint_cfg)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (cfg["dbname"],))
            if cur.fetchone() is None:
                print(f"Creating database '{cfg['dbname']}'...")
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(cfg["dbname"])))
            else:
                print(f"Database '{cfg['dbname']}' already exists.")
    finally:
        conn.close()


def execute_sql_file(cur, path: Path) -> None:
    """Execute a SQL script file."""
    sql_text = path.read_text(encoding="utf-8")
    cur.execute(sql_text)


def load_csv(cur, table_name: str, csv_path: Path, delimiter: str = ";") -> int:
    """Bulk-load a UTF-8 CSV into PostgreSQL using COPY FROM STDIN."""
    copy_stmt = (
        f"COPY {table_name} FROM STDIN WITH (FORMAT csv, HEADER true, DELIMITER '{delimiter}', NULL '', ENCODING 'UTF8')"
    )
    with open(csv_path, "r", encoding="utf-8") as f:
        cur.copy_expert(copy_stmt, f)
    cur.execute(f"SELECT COUNT(*) FROM {table_name}")
    return int(cur.fetchone()[0])


def main() -> None:
    parser = argparse.ArgumentParser(description="CommerceLens PostgreSQL ETL Loader")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--dbname", default=None)
    parser.add_argument("--user", default=None)
    parser.add_argument("--password", default=None)
    args = parser.parse_args()

    cfg = resolve_db_config(args)
    ensure_database_exists(cfg)

    conn = psycopg2.connect(**cfg)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            print("1. Creating schema...")
            execute_sql_file(cur, SQL_DIR / "01_create_schema.sql")

            print("2. Loading cleaned CSVs...")
            for table, filename in CSV_TABLE_MAP.items():
                csv_path = CLEANED_DIR / filename
                if not csv_path.exists():
                    raise FileNotFoundError(f"Missing cleaned CSV: {csv_path}")
                count = load_csv(cur, table, csv_path)
                print(f"   Loaded {table:<16}: {count:>7,} rows")

            segments_csv = CLEANED_DIR / "customer_segments_export.csv"
            if segments_csv.exists():
                seg_count = load_csv(cur, "customer_segments", segments_csv, delimiter=",")
                print(f"   Loaded {'customer_segments':<16}: {seg_count:>7,} rows")

            print("3. Normalizing geolocations (3NF)...")
            execute_sql_file(cur, SQL_DIR / "02_normalize_geolocations.sql")

            print("4. Checking referential integrity...")
            orphan_queries = [
                ("sellers_without_geo", "SELECT COUNT(*) FROM sellers_list s LEFT JOIN geolocations g ON s.geolocation_id = g.geolocation_id WHERE g.geolocation_id IS NULL"),
                ("customers_without_geo", "SELECT COUNT(*) FROM customer_list c LEFT JOIN geolocations g ON c.geolocation_id = g.geolocation_id WHERE g.geolocation_id IS NULL"),
                ("orders_without_customer", "SELECT COUNT(*) FROM orders o LEFT JOIN customer_list c ON o.customer_trx_id = c.customer_trx_id WHERE c.customer_trx_id IS NULL"),
                ("items_without_order", "SELECT COUNT(*) FROM order_items oi LEFT JOIN orders o ON oi.order_id = o.order_id WHERE o.order_id IS NULL"),
                ("items_without_product", "SELECT COUNT(*) FROM order_items oi LEFT JOIN products p ON oi.product_id = p.product_id WHERE p.product_id IS NULL"),
                ("items_without_seller", "SELECT COUNT(*) FROM order_items oi LEFT JOIN sellers_list s ON oi.seller_id = s.seller_id WHERE s.seller_id IS NULL"),
                ("payments_without_order", "SELECT COUNT(*) FROM order_payments op LEFT JOIN orders o ON op.order_id = o.order_id WHERE o.order_id IS NULL"),
                ("reviews_without_order", "SELECT COUNT(*) FROM order_reviews r LEFT JOIN orders o ON r.order_id = o.order_id WHERE o.order_id IS NULL"),
            ]
            for name, q in orphan_queries:
                cur.execute(q)
                cnt = int(cur.fetchone()[0])
                if cnt != 0:
                    raise RuntimeError(f"Orphan check failed for {name}: {cnt}")
                print(f"   {name:<25}: 0 orphans (PASS)")

            print("5. Creating Power BI analytical views...")
            execute_sql_file(cur, SQL_DIR / "04_bi_views.sql")
            print("\nPostgreSQL setup and ETL completed successfully!")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
