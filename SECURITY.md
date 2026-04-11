# Security

## Reporting a vulnerability

If you believe you have found a security vulnerability in this project, please report it responsibly:

- **Preferred:** Open a [private security advisory](https://github.com/madhukoseke/age-of-ai-agents/security/advisories/new) on GitHub so maintainers can address it before public disclosure.
- **Alternatively:** Contact the project maintainers (e.g. via the email or contact method listed in the repository) with a clear description of the issue and steps to reproduce. Please do not open a public issue for active security vulnerabilities.

We will acknowledge your report and work with you to understand and address the issue.

## Threat model and safe deployment

This repository is intended as a **reference implementation** for Google ADK multi-agent patterns. The default configuration uses **mock data tools** unless you opt in to real integrations (for example `USE_REAL_DB` and `DATABASE_URL`).

- **`adk web`:** suitable for **local development only**; do not expose it to the public internet without TLS, authentication, and rate limiting in front of it.
- **Agent-authored SQL:** if enabled, assume the model can attempt broad `SELECT`s; use least-privilege DB roles, timeouts, and capped result sets (see `tools_real_example.py`).
- **HTTP / webpage tools:** real fetch implementations must mitigate **SSRF** (URL allowlists, block RFC1918 ranges) before production use.
- **Logs:** avoid emitting raw connection strings or API keys in structured logs.

For a concise overview, see the [Threat model and safe deployment](README.md#threat-model-and-safe-deployment) section in the README.

## Do not commit secrets

- **Never** commit API keys, passwords, or other secrets to the repository.
- Use `.env` for local configuration and ensure `.env` is listed in `.gitignore` (it is). Copy `.env.example` to `.env` and fill in values locally.
- If you accidentally commit a secret, rotate it immediately (revoke the old key and create a new one) and remove the secret from the repository history (e.g. using `git filter-branch` or GitHub's secret scanning and support).
