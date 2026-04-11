"""Deterministic tests for tool helpers (no live Gemini or network)."""

import json
from unittest import mock

from age_of_ai_agents.tools import query_sql, search_github_repos


def test_query_sql_mock_without_real_db_env(monkeypatch):
    monkeypatch.delenv("USE_REAL_DB", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    out = query_sql("SELECT 1")
    assert out["status"] == "success"
    assert "mock" in out["summary"].lower()


def test_query_sql_real_db_path_does_not_return_mock_success(monkeypatch):
    monkeypatch.setenv("USE_REAL_DB", "1")
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/db")
    out = query_sql("SELECT 1")
    assert out["status"] == "error"
    assert out.get("error")
    assert "Mock" not in (out.get("summary") or "")


def test_search_github_repos_parses_response():
    payload = {
        "items": [
            {
                "full_name": "demo/repo",
                "description": "Example",
                "html_url": "https://github.com/demo/repo",
                "stargazers_count": 99,
            }
        ],
        "total_count": 1,
    }

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def read(self):
            return json.dumps(payload).encode()

    with mock.patch("urllib.request.urlopen", return_value=FakeResp()):
        out = search_github_repos("demo", limit=1)

    assert out["status"] == "success"
    assert len(out["repos"]) == 1
    assert out["repos"][0]["name"] == "demo/repo"
    assert out["repos"][0]["stars"] == 99


def test_search_github_repos_handles_request_error():
    with mock.patch("urllib.request.urlopen", side_effect=OSError("network down")):
        out = search_github_repos("anything")

    assert out["status"] == "error"
    assert "network down" in out["error"].lower()
