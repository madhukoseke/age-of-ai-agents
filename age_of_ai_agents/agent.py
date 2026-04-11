"""
Age of AI Agents — The Research Empire.

Architecture (from "The Age of AI Agents: Lessons from Age of Empires"):

  - Villagers    = Tool-calling agents (web_researcher, database_analyst)
  - Military     = Specialists (report_writer, fact_checker)
  - Build order  = ParallelAgent (gather) → SequentialAgent (check → report)
  - Town Center  = root_agent orchestrating the research campaign

Run from project root:
  adk run age_of_ai_agents   # CLI
  adk web .                  # Web UI (select age_of_ai_agents)
"""

import os

from dotenv import load_dotenv
from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.parallel_agent import ParallelAgent
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.apps.app import App
from google.adk.tools import google_search

from age_of_ai_agents.tools import (
    analyze_code_snippet,
    fetch_webpage,
    format_markdown,
    generate_doc_block,
    query_sql,
    search_github_repos,
    suggest_test_cases,
    summarize_text,
    verify_claim,
)

load_dotenv()

# --- Constants ---
# Override with env GEMINI_MODEL if you hit quota on one model (e.g. use gemini-2.5-flash).
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

# === VILLAGERS (Resource Gatherers) ===
# Like villagers: they use tools to gather; we don't micromanage every swing.

web_researcher = LlmAgent(
    name="web_researcher",
    model=GEMINI_MODEL,
    description="Searches the web and summarizes content. Use for open-ended research (e.g. top N X) or when given URLs.",
    instruction="""You are a web research specialist.
    - For "top N repositories" or GitHub-style searches: use search_github_repos with a clear query (e.g. "ai machine learning"), then summarize the repos (name, description, stars, url).
    - For other open-ended research (e.g. "trends in X"): use google_search with a clear query, then summarize and cite sources.
    - When the user provides a specific URL: use fetch_webpage to get that page, then summarize.
    Return structured, concise summaries ready for the next step. Always note your sources.""",
    tools=[search_github_repos, google_search, fetch_webpage, summarize_text],
    output_key="web_research_result",
)

database_analyst = LlmAgent(
    name="database_analyst",
    model=GEMINI_MODEL,
    description="Queries and analyzes data (mock DB in this demo).",
    instruction="""You are a data analyst.
    When asked for data or metrics, use query_sql for structured queries.
    Summarize results and highlight key numbers.
    Return clean summaries for reporting.""",
    tools=[query_sql, summarize_text],
    output_key="database_analysis_result",
)

# === MILITARY (Specialists) ===
# Each does one thing well — like archers vs cavalry.

report_writer = LlmAgent(
    name="report_writer",
    model=GEMINI_MODEL,
    description="Writes clear, structured reports from research and data.",
    instruction="""You are a report writer.
    Use the intelligence and analysis in the conversation/state to produce a short report.
    Use format_markdown for structure. Be clear and cite sources when available.
    Output only the report content.""",
    tools=[format_markdown],
    output_key="final_report",
)

fact_checker = LlmAgent(
    name="fact_checker",
    model=GEMINI_MODEL,
    description="Verifies claims against available evidence.",
    instruction="""You are a fact-checker.
    Review the key claims in the gathered research. Use verify_claim for important assertions.
    Summarize: what is well-supported vs what needs a caveat.
    Output a brief fact-check summary.""",
    tools=[verify_claim],
    output_key="fact_check_result",
)

# === ARMY COMPOSITION (Workflows) ===
# Parallel = economic boom (gather from multiple sources at once).
# Sequential = campaign (gather → check → report).

intelligence_gathering = ParallelAgent(
    name="intelligence_phase",
    sub_agents=[web_researcher, database_analyst],
    description="Gathers intelligence in parallel from web and data.",
)

research_pipeline = SequentialAgent(
    name="research_campaign",
    sub_agents=[intelligence_gathering, fact_checker, report_writer],
    description="Runs: parallel gather → fact-check → report.",
)

# === CODE QUALITY PIPELINE (from article: project_coordinator) ===
# Sequential: code review → documentation → test suggestions.

code_reviewer = LlmAgent(
    name="code_reviewer",
    model=GEMINI_MODEL,
    description="Reviews code for bugs, style, and security issues.",
    instruction="""You are a code reviewer. Use analyze_code_snippet for the code provided, then write a concise review: bugs, style, security, and best-practice suggestions. Output your review clearly.""",
    tools=[analyze_code_snippet],
    output_key="code_review_result",
)

documentation_writer = LlmAgent(
    name="documentation_writer",
    model=GEMINI_MODEL,
    description="Writes documentation from code or specifications.",
    instruction="""You are a documentation writer. Use the conversation/state (code or spec) to produce clear docs. Use generate_doc_block or format_markdown for structure. Output documentation only.""",
    tools=[generate_doc_block, format_markdown],
    output_key="documentation_result",
)

test_generator = LlmAgent(
    name="test_generator",
    model=GEMINI_MODEL,
    description="Suggests test cases or unit tests for given code or behavior.",
    instruction="""You are a test generator. Use suggest_test_cases for the subject, then provide concrete test cases or example unit test code. Be concise and practical.""",
    tools=[suggest_test_cases],
    output_key="test_suggestions_result",
)

code_quality_campaign = SequentialAgent(
    name="code_quality_campaign",
    sub_agents=[code_reviewer, documentation_writer, test_generator],
    description="Runs: code review → documentation → test generation.",
)

# === TOWN CENTER (Orchestrator) ===
# Coordinates both research and code-quality campaigns.

root_agent = LlmAgent(
    name="research_commander",
    model=GEMINI_MODEL,
    description="Commands research and code-quality operations. Delegates to research_campaign or code_quality_campaign.",
    instruction="""You are the Research Commander.

    Delegate based on the user's request:
    - Research topics, "research X", "summarize X", "top N X", data/reports: deploy research_campaign (intelligence_phase → fact_checker → report_writer). Then present the report and any caveats.
    - Code review, documentation, tests, "review this code", "document this", "write tests for": deploy code_quality_campaign (code_reviewer → documentation_writer → test_generator). Then present the combined output.

    You coordinate; you do not do the specialist work yourself. Choose the right pipeline and delegate.""",
    sub_agents=[research_pipeline, code_quality_campaign],
)

# Wrap in App with a valid identifier (letters, digits, underscores only).
# ADK uses the folder name as app name when only root_agent is present; "age-of-ai-agents"
# contains hyphens and fails validation. This ensures "age_of_ai_agents" is used.
app = App(name="age_of_ai_agents", root_agent=root_agent)
