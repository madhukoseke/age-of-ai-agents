"""
Example real implementations for data engineers.

Copy the function(s) you need into tools.py and install the required driver.
Set DATABASE_URL (or DB-specific env) in .env.

- query_sql: Postgres/Redshift (psycopg2) or use BigQuery/Snowflake snippet below.
- fetch_webpage: real HTTP fetch for internal docs.
- verify_claim: simple SQL-based verification using your query_sql.
"""

from __future__ import annotations

import os

# Optional: only if using Postgres/Redshift
# import psycopg2
# from psycopg2.extras import RealDictCursor

MAX_ROWS = 1000  # Cap result size for agent safety


def query_sql_postgres(query: str) -> dict:
    """
    Real query_sql for Postgres/Redshift.
    pip install psycopg2-binary
    .env: DATABASE_URL=postgresql://user:pass@host:5432/dbname
    """
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
    except ImportError:
        return {
            "status": "error",
            "error": "psycopg2 not installed. pip install psycopg2-binary",
            "query": query[:200],
            "rows": [],
        }
    url = os.getenv("DATABASE_URL")
    if not url:
        return {"status": "error", "error": "DATABASE_URL not set", "query": query[:200], "rows": []}
    # Optional: block destructive or non-SELECT
    q = query.strip().upper()
    if q.startswith(("INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER", "TRUNCATE")):
        return {"status": "error", "error": "Only SELECT is allowed", "query": query[:200], "rows": []}
    try:
        with psycopg2.connect(url) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query)
                rows = cur.fetchmany(MAX_ROWS)
        list_rows = [dict(r) for r in rows]
        return {
            "status": "success",
            "query": query[:500],
            "rows": list_rows,
            "row_count": len(list_rows),
            "summary": f"Returned {len(list_rows)} rows (capped at {MAX_ROWS}).",
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "query": query[:200], "rows": []}


def query_sql_bigquery(query: str) -> dict:
    """
    Real query_sql for BigQuery.
    pip install google-cloud-bigquery
    .env: GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS for service account.
    """
    try:
        from google.cloud import bigquery
    except ImportError:
        return {
            "status": "error",
            "error": "google-cloud-bigquery not installed",
            "query": query[:200],
            "rows": [],
        }
    q = query.strip().upper()
    if q.startswith(("INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER", "TRUNCATE")):
        return {"status": "error", "error": "Only SELECT is allowed", "query": query[:200], "rows": []}
    try:
        client = bigquery.Client()
        job = client.query(query)
        rows_iter = job.result(max_results=MAX_ROWS)
        rows = [dict(row) for row in rows_iter]
        return {
            "status": "success",
            "query": query[:500],
            "rows": rows,
            "row_count": len(rows),
            "summary": f"Returned {len(rows)} rows (capped at {MAX_ROWS}).",
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "query": query[:200], "rows": []}


def fetch_webpage_real(url: str) -> dict:
    """
    Real fetch for internal docs (e.g. Confluence, runbooks).
    pip install httpx
    """
    try:
        import httpx
    except ImportError:
        return {"status": "error", "url": url, "content": "httpx not installed", "title": ""}
    try:
        r = httpx.get(url, follow_redirects=True, timeout=15)
        r.raise_for_status()
        text = r.text
        # Naive: strip HTML tags for LLM. For production, use BeautifulSoup or a markdown converter.
        if "<" in text:
            import re
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"\s+", " ", text).strip()
        return {
            "status": "success",
            "url": url,
            "content": text[:15000],  # cap size
            "title": url.split("/")[-1] or "Page",
        }
    except Exception as e:
        return {"status": "error", "url": url, "content": str(e), "title": ""}


def verify_claim_via_sql(claim: str, check_query: str, query_runner: callable) -> dict:
    """
    Verify a claim by running a SQL check and letting the agent compare.
    In agent instructions, you'd say: "Use verify_claim with the claim and a SQL query that checks it."
    query_runner is your real query_sql (e.g. query_sql_postgres).
    """
    result = query_runner(check_query)
    if result.get("status") != "success":
        return {"status": "error", "claim": claim[:200], "verdict": "check_failed", "note": result.get("error", "Unknown error")}
    rows = result.get("rows", [])
    return {
        "status": "success",
        "claim": claim[:200],
        "verdict": "check_completed",
        "note": f"Check query returned {len(rows)} row(s). Compare to claim to verify.",
        "check_result": rows[:5],
    }
