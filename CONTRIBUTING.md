# Contributing to Age of AI Agents

Thank you for your interest in contributing. This project follows the [Age of Empires metaphor](age-of-ai-agents-article.md): specialized agents (villagers, military, Town Center) working together.

## Getting started

1. **Clone and set up**
   ```bash
   git clone https://github.com/madhukoseke/age-of-ai-agents.git
   cd age-of-ai-agents
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -e ".[dev]"
   cp .env.example .env
   ```
   Edit `.env` and set `GOOGLE_API_KEY` (get one from [Google AI Studio](https://aistudio.google.com/app/apikey)).

2. **Run the agent** (from project root)
   ```bash
   adk run age_of_ai_agents   # Interactive CLI
   adk web . --port 8000      # Web UI at http://127.0.0.1:8000 (select age_of_ai_agents)
   ```

3. **Run tests**
   ```bash
   pytest
   ```
   (Or `pytest tests/ -v`. Do not pass `-.` or `.` as an argument or pytest will error.)

## How to contribute

- **Bug reports and feature ideas:** Open a [GitHub Issue](https://github.com/madhukoseke/age-of-ai-agents/issues). Describe what you expected and what happened.
- **Code and docs:** Open a Pull Request (the repo includes a PR template). Keep changes focused; mention the issue number if applicable.
- **Publishing / going public:** Maintainers should follow [MAINTAINERS.md](MAINTAINERS.md) for GitHub settings, URLs, and releases.

### Adding a tool

- Implement the tool (e.g. in `age_of_ai_agents/tools.py` or a new module). Tools are plain Python functions; the agent uses their docstrings and signatures.
- If the tool is for data-engineering use cases (DB, APIs, pipelines), document it in [DATA_ENGINEER_GUIDE.md](DATA_ENGINEER_GUIDE.md).
- Add a short note in README or CONTRIBUTING if the tool is user-facing.

### Adding an agent

- Follow the existing pattern: define an `LlmAgent` (or workflow agent) in `age_of_ai_agents/agent.py`, then wire it into the pipeline or commander.
- Use the Age-of-Empires naming where it fits: villagers (gatherers), military (specialists), Town Center (orchestrator). See [README](README.md) and the [article](age-of-ai-agents-article.md).

## Packaging

- **Source of truth:** runtime and dev dependency pins live in [`pyproject.toml`](pyproject.toml).
- **Local / CI:** `pip install -e ".[dev]"` (or `pip install -r requirements-dev.txt`, which is equivalent).
- **Docker:** the image installs with `pip install .` using `pyproject.toml` only (see [`Dockerfile`](Dockerfile)).

## References

- [ADK documentation](https://google.github.io/adk-docs/)
- [ADK workflow agents](https://google.github.io/adk-docs/agents/workflow-agents/)
- [A2A protocol](https://a2a-protocol.org/latest/) for agent-to-agent delegation
