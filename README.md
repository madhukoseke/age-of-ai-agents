# Age of AI Agents

**Build an empire of specialized AI agents** — inspired by *[The Age of AI Agents: Lessons from Age of Empires](https://medium.com/p/age-of-ai-agents)*.

If you've ever played Age of Empires, you already get the idea: you don't micromanage every unit. You build villagers, soldiers, and scouts; you assign tasks and they execute. This project is a working **multi-agent research system** built the same way with [Google's Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

## What’s in this repo

- **Villagers** = tool-calling agents that gather data (web + DB).
- **Military** = specialists: fact-checker and report writer.
- **Build order** = parallel intelligence gathering → sequential fact-check → report.
- **Town Center** = orchestrator agent that runs the research campaign and delivers the report.

All implemented with ADK’s `LlmAgent`, `ParallelAgent`, and `SequentialAgent`.

## Architecture

```
                    ┌─────────────────────────┐
                    │   research_commander    │  ← Town Center (orchestrator)
                    │   (root_agent)           │
                    └───────────┬─────────────┘
                                │
                    ┌───────────▼─────────────┐
                    │   research_campaign     │  ← Sequential: gather → check → report
                    │   (SequentialAgent)     │
                    └───────────┬─────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                         │
┌───────▼────────┐    ┌────────▼────────┐    ┌──────────▼──────────┐
│ intelligence_  │    │  fact_checker   │    │   report_writer     │
│ phase (Parallel)│   │  (LlmAgent)     │    │   (LlmAgent)        │
└───────┬────────┘    └─────────────────┘    └─────────────────────┘
        │
   ┌────┴────┐
   │         │
┌──▼──┐  ┌──▼──┐
│ web │  │ DB  │     ← Villagers (tool-calling agents)
│research│analyst│
└─────┘  └─────┘
```

## Prerequisites

- **Python 3.10+**
- **Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Setup

1. **Clone the repo** (or create it from this code):
  ```bash
   git clone https://github.com/madhukoseke/age-of-ai-agents.git
   cd age-of-ai-agents
  ```
2. **Create a virtual environment and install dependencies:**
  ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -U pip
   pip install -e ".[dev]"
  ```
   Runtime dependency versions are pinned in `[pyproject.toml](pyproject.toml)`. `[requirements.txt](requirements.txt)` installs the package for minimal environments (for example the Docker image); contributors should use `pip install -e ".[dev]"` so tests and Ruff are available.
3. **Set your API key:**
  ```bash
   cp .env.example .env
   # Edit .env and set GOOGLE_API_KEY=your_key
  ```

## Run the agent

From the **project root** (`age-of-ai-agents/`):

```bash
# Interactive CLI
adk run age_of_ai_agents

# Web UI (local development only — do not expose to the public internet)
adk web . --port 8000
# Open http://localhost:8000, select "age_of_ai_agents", and chat.
```

Give the **research_commander** a topic (e.g. “Research recent trends in renewable energy” or “Summarize what we know about AI agents”). It will delegate to the research pipeline: parallel gather → fact-check → report.

## Troubleshooting

### 429 RESOURCE_EXHAUSTED (quota exceeded)

If you see `429 RESOURCE_EXHAUSTED` or "You exceeded your current quota", the Gemini API free tier for the current model is exhausted. Options:

1. **Wait and retry** — The error may include a retry delay (e.g. "Please retry in 42s"). Rate limits reset over time.
2. **Check quota** — In [Google AI Studio](https://aistudio.google.com/) check your API key and usage; see [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) and [rate limit dashboard](https://ai.dev/rate-limit).
3. **Use another model** — Set `GEMINI_MODEL` in `.env` to a model that has quota **and supports tool/function calling** (e.g. `gemini-2.0-flash`, `gemini-1.5-flash`). Do not use a model that does not support tools (e.g. some variants of `gemini-2.5-flash` may return 400 for tool use).
4. **Billing** — Paid plans have higher limits; see [Google AI pricing](https://ai.google.dev/pricing).

### 503 UNAVAILABLE (high demand)

If `adk run` crashes with `google.genai.errors.ServerError: 503 UNAVAILABLE` and a message like *"This model is currently experiencing high demand"*, the **Gemini endpoint is temporarily overloaded** for the model you are using (this is not a bug in this repository).

1. **Retry** — Wait a minute and run the same prompt again; spikes are often short-lived.
2. **Switch model** — In `.env`, set `GEMINI_MODEL` to another **tool-capable** model (see the 400 section below). For example try `gemini-1.5-flash` or keep `gemini-2.0-flash` and retry later.
3. **Upgrade path** — If 503s persist, check [status](https://status.cloud.google.com/) and your key’s region / billing tier on [Google AI Studio](https://aistudio.google.com/).

### 400 INVALID_ARGUMENT — "Tool use with function calling is unsupported by the model"

If you see `unhandled errors in a TaskGroup` and the underlying error is **400 INVALID_ARGUMENT** with message *"Tool use with function calling is unsupported by the model"*, the model set in `GEMINI_MODEL` does not support tool calling. This project’s agents use tools (search, SQL, etc.), so the model must support function calling.

**Fix:** In `.env`, set `GEMINI_MODEL` to a model that supports tools, or remove `GEMINI_MODEL` to use the default (`gemini-2.0-flash`). For example:

```bash
# In .env — use a model that supports tool calling
GEMINI_MODEL=gemini-2.0-flash
# or
GEMINI_MODEL=gemini-1.5-flash
```

## Threat model and safe deployment

By default this project is a **local research demo**: tools such as `query_sql` return mock data unless you explicitly enable a real database. Treat `**adk web` as a development UI only**; it is not hardened for untrusted users or public exposure. If you put any HTTP surface on the internet, use **TLS**, an **authenticated reverse proxy**, and **network isolation**.

Enabling `**USE_REAL_DB` and `DATABASE_URL`** lets an LLM submit SQL. Use a **read-only database role**, **statement timeouts**, **row limits**, and preferably a **dedicated read replica**. Any real `**fetch_webpage` / HTTP** tool should use **URL allowlists** and block **SSRF** to internal networks.

Tool errors may include database or network messages; avoid logging those verbatim in production without **redaction**.

## Dependency upgrades

Direct dependencies are pinned in `[pyproject.toml](pyproject.toml)` for reproducible installs. To upgrade `google-adk` or other pins, edit that file, run tests and `adk run age_of_ai_agents` locally, then update `[CHANGELOG.md](CHANGELOG.md)`. [Dependabot](.github/dependabot.yml) proposes weekly pip updates for review.

## Project layout

```
age-of-ai-agents/
├── README.md
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── CHANGELOG.md
├── MAINTAINERS.md
├── .env.example
├── .gitignore
├── age_of_ai_agents/
│   ├── __init__.py
│   ├── agent.py                # Root agent + pipeline (ADK entrypoint)
│   ├── tools.py                 # Mock tools (fetch_webpage, query_sql, etc.)
│   ├── tools_real_example.py    # Example real DB tools (Postgres, BigQuery)
│   └── research_smoke.evalset.json  # Sample eval set for adk eval
├── DATA_ENGINEER_GUIDE.md       # Data-engineering use cases and real-tool wiring
└── age-of-ai-agents-article.md  # Companion article (Age of Empires metaphor)
```

- `**age_of_ai_agents/agent.py**` — Defines villagers, specialists, parallel/sequential workflows, and `root_agent`. This is what `adk run age_of_ai_agents` and `adk web .` load.
- `**age_of_ai_agents/tools.py**` — Tools used by the “villager” agents. Replace or extend with real APIs (e.g. ADK’s `google_search`, your DB) for production.
- **For data engineers** — See [DATA_ENGINEER_GUIDE.md](DATA_ENGINEER_GUIDE.md) for dataset research, pipeline monitoring, and wiring real `query_sql` / `fetch_webpage`.

## Concepts from the article


| Age of Empires      | This project                                                  |
| ------------------- | ------------------------------------------------------------- |
| Villagers           | `web_researcher`, `database_analyst` (tool-calling agents)    |
| Military units      | `fact_checker`, `report_writer` (specialists)                 |
| Town Center         | `research_commander` (orchestrator)                           |
| Build order         | `ParallelAgent` (gather) → `SequentialAgent` (check → report) |
| Scout before commit | Research phase before fact-check and report                   |


## Going further

- **Real tools:** Add [ADK’s Google Search](https://google.github.io/adk-docs/tools/) and your own DB/API tools in `tools.py`.
- **A2A (agent-to-agent):** To delegate to a partner's agent over the network, add a `RemoteA2aAgent` as a sub_agent of your commander. You need the partner's agent card URL (e.g. `https://partner-api.com/.well-known/agent.json`). In `age_of_ai_agents/agent.py`: `from google.adk.a2a import RemoteA2aAgent` then create `RemoteA2aAgent(name="partner_agent", description="...", agent_card_url="...")` and add it to `root_agent.sub_agents` or to a dedicated pipeline. See [A2A protocol](https://a2a-protocol.org/latest/) and ADK A2A docs.
- **More patterns:** See [ADK workflow agents](https://google.github.io/adk-docs/agents/workflow-agents/) for more Sequential/Parallel/Loop patterns.

## Eval and Docker

- **Eval:** A minimal eval set is in `age_of_ai_agents/research_smoke.evalset.json`. Run `adk eval . age_of_ai_agents/research_smoke.evalset.json` from the project root (requires `GOOGLE_API_KEY`).
- **Docker:** From the project root, run `docker build -t age-of-ai-agents .` then `docker run --env-file .env -it age-of-ai-agents` (or pass `-e GOOGLE_API_KEY=your_key`). The image installs the package from `pyproject.toml`, runs as a **non-root** user, and the default command is `adk run age_of_ai_agents`.

## Open source and publishing

The repo includes **MIT** [LICENSE](LICENSE), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), CI, Dependabot (pip and GitHub Actions), [CODEOWNERS](.github/CODEOWNERS), and a [pull request template](.github/pull_request_template.md). Before going **public** on GitHub or cutting releases, use the checklist in [MAINTAINERS.md](MAINTAINERS.md) (branch protection, URL alignment, secret hygiene).

## References

- [ADK documentation](https://google.github.io/adk-docs/)
- [A2A protocol](https://a2a-protocol.org/latest/)
- [ADK workflow agents](https://google.github.io/adk-docs/agents/workflow-agents/)

---

*The villager who gathers wood all day beats the knight who wanders aimlessly. Specialization and coordination win games — and build great AI systems.*