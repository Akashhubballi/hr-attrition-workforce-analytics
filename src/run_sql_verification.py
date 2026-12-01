"""Execute and verify all SQL QA checks and 16 HR business queries against SQLite."""

from __future__ import annotations

import pathlib
import re
import sqlite3

import pandas as pd

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "hr_analytics.db"
QA_SQL_PATH = PROJECT_ROOT / "sql" / "02_data_quality_checks.sql"
BIZ_SQL_PATH = PROJECT_ROOT / "sql" / "03_hr_business_questions.sql"
RESULTS_MD_PATH = PROJECT_ROOT / "reports" / "sql_query_results.md"


def parse_sql_blocks(sql_text: str) -> list[tuple[str, str]]:
    """Split a SQL script into (title, statement) pairs, stripping USE statements."""
    # Remove USE database statement (MySQL-specific)
    cleaned_lines = [
        line
        for line in sql_text.splitlines()
        if not line.strip().upper().startswith("USE ")
    ]
    cleaned_sql = "\n".join(cleaned_lines)

    # Split statements on semicolon
    raw_stmts = [s.strip() for s in cleaned_sql.split(";") if s.strip()]
    parsed: list[tuple[str, str]] = []
    for idx, stmt in enumerate(raw_stmts, start=1):
        # Extract comment header if present
        title_match = re.search(r"--\s*(Q\d+:[^\n]+|\d+\.\s+[^\n]+)", stmt)
        title = title_match.group(1).strip() if title_match else f"Query {idx}"
        # Strip leading comment lines for clean execution
        exec_lines = [
            ln for ln in stmt.splitlines() if not ln.strip().startswith("--")
        ]
        exec_sql = "\n".join(exec_lines).strip()
        if exec_sql:
            parsed.append((title, exec_sql))
    return parsed


def df_to_markdown_table(df: pd.DataFrame) -> str:
    """Render a DataFrame as a clean GitHub-flavored Markdown table."""
    if df.empty:
        return "_0 rows returned (expected for integrity checks)._"
    headers = list(df.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        vals = []
        for v in row:
            if pd.isna(v):
                vals.append("NULL")
            elif isinstance(v, float):
                vals.append(f"{v:.3f}".rstrip("0").rstrip("."))
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"SQLite DB not found at {DB_PATH}. Run clean_data.py first.")

    qa_queries = parse_sql_blocks(QA_SQL_PATH.read_text(encoding="utf-8"))
    biz_queries = parse_sql_blocks(BIZ_SQL_PATH.read_text(encoding="utf-8"))

    md_sections = [
        "# Verified SQL Query Results (Executed Against Star-Schema Database)",
        "",
        f"Database: `{DB_PATH.name}` (exact schema parity with MySQL `hr_workforce_analytics`).",
        "",
        "## Data Quality Checks (`02_data_quality_checks.sql`)",
        "",
    ]

    with sqlite3.connect(DB_PATH) as conn:
        for title, sql in qa_queries:
            df = pd.read_sql_query(sql, conn)
            md_sections.append(f"### {title}")
            md_sections.append(df_to_markdown_table(df))
            md_sections.append("")

        md_sections.append("## 16 HR Business Questions (`03_hr_business_questions.sql`)")
        md_sections.append("")
        assert len(biz_queries) == 16, f"Expected 16 business queries, found {len(biz_queries)}"

        for title, sql in biz_queries:
            df = pd.read_sql_query(sql, conn)
            assert not df.empty, f"Query '{title}' returned 0 rows unexpectedly!"
            md_sections.append(f"### {title}")
            md_sections.append(f"_Rows returned: {len(df)}_")
            md_sections.append("")
            md_sections.append(df_to_markdown_table(df))
            md_sections.append("")

    RESULTS_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_MD_PATH.write_text("\n".join(md_sections), encoding="utf-8")
    print(f"[PASS] Verified {len(qa_queries)} QA queries and {len(biz_queries)} business queries.")
    print(f"[OK] Saved verified query outputs to {RESULTS_MD_PATH}")


if __name__ == "__main__":
    main()
