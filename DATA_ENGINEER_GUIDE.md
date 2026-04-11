# Using This Repo as a Data Engineer

This repo is a **multi-agent research system** (Google ADK): parallel data gathering → fact-check → report. As a data engineer, you can turn it into a real “research and reporting” layer on top of your data stack.

---

## 1. How It Fits Your World

| Repo concept        | Data-engineering analog                          |
|---------------------|---------------------------------------------------|
| **Villagers**       | Agents that pull from **DB/catalog** and **web/APIs** |
| **Database analyst**| Your “query data & summarize” agent (real SQL)     |
| **Web researcher**  | Docs, runbooks, external APIs, internal wikis     |
| **Fact checker**    | Sanity checks, anomaly flags, data-quality rules   |
| **Report writer**   | Data summaries, pipeline reports, documentation   |

**Core idea:** One prompt (e.g. “Research our Q4 sales data quality”) → parallel gather from DB + web → fact-check → final report. No hand-written ETL for the report.

---

## 2. Best Ways to Put It to Real Use

### A. **Data quality / dataset research (recommended first use)**

**Goal:** For any dataset or table, get a short “research report”: what it is, sample stats, quality notes, and caveats.

**Flow:**
1. **DB analyst** runs `query_sql` (and optionally metadata/schema queries) on your warehouse.
2. **Web researcher** (optional) pulls internal docs or runbooks from URLs.
3. **Fact checker** validates a few key claims (e.g. “row count is X”, “column Y has no nulls”).
4. **Report writer** produces a one-page summary.

**Example prompts:**
- “Research the `orders` table in our analytics schema: schema, row count, key metrics, and any quality issues.”
- “Summarize our customer events dataset: what it contains, freshness, and known caveats.”

**What you need:** Replace mock `query_sql` in `tools.py` with a real DB connection (see Section 3).

---

### B. **Pipeline / orchestration monitoring reports**

**Goal:** Turn pipeline runs (Airflow, dbt, Dagster, etc.) into a short narrative report: what ran, what failed, what’s anomalous.

**Flow:**
1. **DB analyst** queries your **metadata store** (e.g. `airflow`/`dbt` tables, or a metrics DB) via `query_sql`.
2. **Web researcher** can hit status pages or runbook URLs if you expose them.
3. **Fact checker** checks claims like “all critical DAGs succeeded” or “no runs older than 24h.”
4. **Report writer** outputs a daily or on-demand summary.

**Example prompts:**
- “Research last 24 hours of pipeline runs: successes, failures, and any long-running jobs.”
- “Summarize dbt run status for the analytics project and highlight failures.”

**What you need:**  
- Real `query_sql` against the DB that stores run history.  
- Optionally: a small “metadata” tool that calls your orchestrator’s API (Airflow REST, dbt Cloud, etc.) and returns JSON; the agent can use that like “web” data.

---

### C. **Data discovery and documentation**

**Goal:** Answer “what do we have about X?” by combining catalog + docs, then produce a discovery report or data dictionary snippet.

**Flow:**
1. **DB analyst** queries **data catalog / metadata** (e.g. `information_schema`, custom catalog tables, or a catalog API wrapped in a tool).
2. **Web researcher** fetches internal docs, Confluence/Notion links, or API specs from URLs.
3. **Fact checker** verifies that described tables/columns actually exist (via SQL or catalog).
4. **Report writer** produces a short discovery report or doc block.

**Example prompts:**
- “Research what data we have on customer subscriptions: tables, owners, and where it’s documented.”
- “Generate a one-page data dictionary for the `analytics.fct_orders` table.”

**What you need:** Real `query_sql` (and optionally a catalog API tool) and real `fetch_webpage` (or an internal docs API).

---

### D. **Ad-hoc business questions with a report**

**Goal:** Let stakeholders ask a question in plain language; the system runs the right queries and returns a short report (with optional sanity checks).

**Flow:**
1. **DB analyst** interprets the question, writes and runs SQL (via `query_sql`), summarizes.
2. **Web researcher** (optional) pulls in definitions or policy from a URL.
3. **Fact checker** checks 1–2 key numbers (e.g. “revenue is in expected range”).
4. **Report writer** formats the answer and caveats.

**Example prompts:**
- “What were our top 5 products by revenue last quarter, and how does that compare to the previous quarter?”
- “Research our monthly active user trend for the last 6 months and summarize.”

**What you need:** Real `query_sql` with safe execution (read-only role, validation, or parameterized queries). Optional: real `fetch_webpage` for internal docs.

---

## 3. Making It Production-Ready: Replace the Mock Tools

The repo ships with **mock** tools. For real use, replace (or add) these in `age_of_ai_agents/tools.py`.

### 3.1 `query_sql` — your data warehouse

- **Postgres / Redshift / etc.:** Use `psycopg2` or `sqlalchemy` with a read-only user and connection from env (e.g. `DATABASE_URL`).
- **BigQuery:** Use `google-cloud-bigquery`; run `client.query(query).to_dataframe()` (or dict rows) and return a small result set + row count.
- **Snowflake:** Use `snowflake-connector-python`; same idea: execute, cap rows (e.g. 1000), return summary + sample.
- **Safety:** Prefer a **read-only** DB role, optional allowlist of schemas/tables, and a **row limit** (e.g. 10k) so the agent can’t overload the warehouse.

**Copy-paste examples:** See `age_of_ai_agents/tools_real_example.py` for drop-in `query_sql_postgres` and `query_sql_bigquery`. In `tools.py`, replace `query_sql` with one of them (or alias it):

```python
# In tools.py, replace the mock query_sql with:
from age_of_ai_agents.tools_real_example import query_sql_postgres as query_sql
# and add psycopg2-binary to pyproject.toml dependencies + DATABASE_URL to .env
```

Example shape to return (so the agent and report writer can use it):

```python
return {
    "status": "success",
    "query": query,
    "rows": [...],        # list of dicts or first N rows
    "row_count": 42,
    "summary": "Brief summary for the LLM"
}
```

### 3.2 `fetch_webpage` — internal docs and APIs

- For **internal URLs** (Confluence, Notion, runbooks): use `httpx` or `requests`; optionally strip HTML and pass plain text or markdown.
- For **public search:** you can plug ADK’s [Google Search tool](https://google.github.io/adk-docs/tools/) for the web_researcher instead of (or in addition to) `fetch_webpage`.

### 3.3 `verify_claim` — data-quality and sanity checks

- **Option 1:** Run a small SQL check (e.g. “SELECT COUNT(*) FROM …”) and compare to the claim (e.g. “row count is ~1M”).
- **Option 2:** Call an internal **data quality** or **metrics** API and compare.
- **Option 3:** Use a search tool so the fact checker can look up external references.

Start simple: implement **Option 1** with your real `query_sql` so the fact checker can verify row counts or simple aggregates.

---

## 4. Quick Start Checklist

1. **Setup**
   - `python -m venv .venv && source .venv/bin/activate`
   - `pip install -U pip && pip install -e ".[dev]"` (runtime pins are in `pyproject.toml`)
   - `cp .env.example .env` and set `GOOGLE_API_KEY`

2. **Run as-is (mock tools)**
   - From repo root: `adk run age_of_ai_agents` (CLI) or `adk web . --port 8000` (UI)
   - Prompt: “Research recent trends in renewable energy” to see the full pipeline (web + DB in parallel → fact-check → report).

3. **Wire one real tool**
   - Implement `query_sql` in `age_of_ai_agents/tools.py` with your warehouse (read-only, row limit).
   - Restart `adk run age_of_ai_agents` and ask: “Research the [your_table] table: schema, row count, and a short summary.”
   - You now have a **dataset research** use case (Section 2A).

4. **Add more use cases**
   - **Monitoring:** Point `query_sql` at Airflow/dbt metadata tables; use prompts from Section 2B.
   - **Discovery:** Add catalog queries (or a catalog tool) and optional `fetch_webpage` for docs; use prompts from Section 2C.
   - **Ad-hoc:** Use Section 2D prompts; tighten safety (allowlist, row limits) as needed.

---

## 5. Where This Sits in Your Stack

- **Upstream:** Your warehouse, data catalog, and (optionally) orchestration metadata and internal docs.
- **This repo:** The “research and reporting” layer: one question → multi-agent gather → fact-check → report.
- **Downstream:** The report can be consumed by humans (Slack/email), or you can add a step to push summaries into a wiki, BI tool, or ticketing system.

You’re not replacing your pipelines or your warehouse; you’re adding an **agent-driven research and reporting** layer that uses them.

---

## 6. References

- [ADK documentation](https://google.github.io/adk-docs/)
- [ADK tools (e.g. Google Search)](https://google.github.io/adk-docs/tools/)
- Repo `README.md` for architecture and run instructions
