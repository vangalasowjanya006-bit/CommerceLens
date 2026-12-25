"""
CommerceLens - Execute & Export SQL Analysis Queries
=================================================

Runs ``sql/03_data_quality_and_orphans.sql`` and ``sql/05_business_analysis.sql``
against the PostgreSQL ``commercelens`` database, validates that every query
succeeds with non-empty results, prints formatted outputs, and saves them to
``reports/sql_analysis_results.md``.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import psycopg2

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"

sys.path.insert(0, str(PROJECT_ROOT))
import config  # type: ignore


def split_sql_statements(sql_text: str) -> list[tuple[str, str]]:
    """Split a SQL script into (title, statement) pairs while stripping comments."""
    # Remove block comments /* ... */
    cleaned = re.sub(r"/\*.*?\*/", "", sql_text, flags=re.DOTALL)
    raw_stmts = [s.strip() for s in cleaned.split(";") if s.strip()]
    results = []
    for idx, stmt in enumerate(raw_stmts, start=1):
        lines = stmt.splitlines()
        comment_lines = [
            ln.lstrip("- ").strip()
            for ln in lines
            if ln.strip().startswith("--") and not set(ln.lstrip("- ").strip()).issubset({"="})
        ]
        code_lines = [ln for ln in lines if not ln.strip().startswith("--") and ln.strip()]
        if not code_lines:
            continue
        title = comment_lines[0] if comment_lines else f"Query {idx}"
        results.append((title, "\n".join(code_lines)))
    return results


def df_to_markdown(df: pd.DataFrame) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table without extra dependencies."""
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in df.itertuples(index=False, name=None):
        vals = [str(v) if v is not None else "" for v in row]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    cfg = config.DB_CONFIG
    conn = psycopg2.connect(**cfg)

    md_sections = ["# CommerceLens – Verified PostgreSQL Query Results\n"]
    try:
        for script_name in ["03_data_quality_and_orphans.sql", "05_business_analysis.sql"]:
            md_sections.append(f"## Script: `{script_name}`\n")
            stmts = split_sql_statements((SQL_DIR / script_name).read_text(encoding="utf-8"))
            print(f"\n=== Executing {script_name} ({len(stmts)} queries) ===")
            for i, (title, query) in enumerate(stmts, start=1):
                df = pd.read_sql_query(query, conn)
                print(f"\n--- [{i}] {title} ({len(df)} rows) ---")
                print(df.to_string(index=False))
                if df.empty:
                    raise RuntimeError(f"Query returned 0 rows unexpectedly: {title}")
                md_sections.append(f"### {i}. {title}\n")
                md_sections.append(df_to_markdown(df))
                md_sections.append("\n")
    finally:
        conn.close()

    out_path = REPORTS_DIR / "sql_analysis_results.md"
    out_path.write_text("\n".join(md_sections), encoding="utf-8")
    print(f"\nSaved all verified SQL results to {out_path}")


if __name__ == "__main__":
    main()
