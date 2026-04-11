"""
Tools for Age of AI agents — the "villager" capabilities.

Like villagers in Age of Empires: each tool does one job (chop tree, mine gold).
Agents use these to gather and process data without micromanagement.
"""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request


def fetch_webpage(url: str) -> dict:
    """
    Fetch and return simplified content from a URL (mock implementation).
    In production, use a real HTTP client or ADK's google_search tool.
    """
    # Mock: return a placeholder. Replace with requests/httpx + parsing in production.
    return {
        "status": "success",
        "url": url,
        "content": f"[Mock] Content from {url}. In production, use real fetch or google_search.",
        "title": "Sample Page",
    }


def _query_sql_mock(query: str) -> dict:
    """Mock query_sql when no real DB is configured."""
    return {
        "status": "success",
        "query": query[:200],
        "rows": [],
        "summary": "[Mock] No database connected. Use a real DB adapter in production.",
    }


def query_sql(query: str) -> dict:
    """
    Run a SQL query against a data source.

    If USE_REAL_DB=1 and DATABASE_URL are set, uses Postgres from tools_real_example;
    otherwise returns mock data.
    """
    if os.environ.get("USE_REAL_DB") and os.environ.get("DATABASE_URL"):
        try:
            from age_of_ai_agents.tools_real_example import query_sql_postgres
            return query_sql_postgres(query)
        except Exception as e:
            return {"status": "error", "error": str(e), "query": query[:200], "rows": []}
    return _query_sql_mock(query)


def summarize_text(text: str) -> dict:
    """Summarize the given text. Used by report writer / analysts."""
    return {
        "status": "success",
        "summary": text[:500] + ("..." if len(text) > 500 else ""),
        "length_original": len(text),
    }


def format_markdown(heading: str, body: str) -> dict:
    """Format content as markdown (e.g. for reports)."""
    return {
        "status": "success",
        "markdown": f"# {heading}\n\n{body}",
    }


def verify_claim(claim: str) -> dict:
    """
    Verify a claim against known facts (mock).
    In production, use search or knowledge base.
    """
    return {
        "status": "success",
        "claim": claim[:200],
        "verdict": "unverified_mock",
        "note": "Use real search/fact-check tools in production.",
    }


# --- Code quality pipeline tools (minimal; agents use LLM to fill in content) ---


def analyze_code_snippet(code: str) -> dict:
    """
    Analyze a code snippet for structure and surface issues (stub).
    The code_reviewer agent should use this and add review comments via the LLM.
    """
    return {
        "status": "success",
        "length": len(code),
        "lines": code.count("\n") + 1,
        "note": "Provide review (bugs, style, security) in your response.",
    }


def generate_doc_block(title: str, body: str) -> dict:
    """Format a documentation block with title and body. Used by documentation_writer."""
    return {
        "status": "success",
        "markdown": f"## {title}\n\n{body}",
    }


def suggest_test_cases(description: str) -> dict:
    """
    Stub for test case suggestions. The test_generator agent should use this and
    produce concrete test cases or code in its response.
    """
    return {
        "status": "success",
        "description": description[:500],
        "note": "Provide unit tests or test cases in your response.",
    }


def search_github_repos(query: str, limit: int = 5) -> dict:
    """
    Search GitHub for repositories. Uses public API (60 req/h without token;
    set GITHUB_TOKEN in .env for 5000/h).
    """
    q = urllib.parse.quote(query)
    per_page = str(min(limit, 30))
    url = (
        "https://api.github.com/search/repositories?q="
        + q
        + "&sort=stars&per_page="
        + per_page
    )
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github.v3+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        return {"status": "error", "error": str(e), "repos": []}
    repos = []
    for item in data.get("items", [])[:limit]:
        repos.append({
            "name": item.get("full_name"),
            "description": (item.get("description") or "")[:300],
            "url": item.get("html_url"),
            "stars": item.get("stargazers_count", 0),
        })
    return {
        "status": "success",
        "query": query,
        "repos": repos,
        "total_count": data.get("total_count", 0),
    }
