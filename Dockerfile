# Age of AI Agents — run with ADK
# Build: docker build -t age-of-ai-agents .
# Run:   docker run --env-file .env -it age-of-ai-agents
# Or:    docker run -e GOOGLE_API_KEY=your_key -it age-of-ai-agents

FROM python:3.12-slim-bookworm

RUN useradd --create-home --uid 1000 appuser

WORKDIR /app

COPY pyproject.toml README.md ./
COPY age_of_ai_agents/ ./age_of_ai_agents/

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir .

USER appuser

CMD ["adk", "run", "age_of_ai_agents"]
