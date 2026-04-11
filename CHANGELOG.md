# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- [MAINTAINERS.md](MAINTAINERS.md) with a pre-public GitHub checklist.
- [.github/CODEOWNERS](.github/CODEOWNERS) and [pull request template](.github/pull_request_template.md).
- Dependabot updates for **GitHub Actions** workflows.

## [0.1.0] - 2026-04-11

### Added

- Hatchling build backend and `[project.optional-dependencies]` `dev` (pytest, Ruff).
- GitHub Actions CI step for Ruff; Dependabot updates for pip dependencies.
- Unit tests for `query_sql` environment routing and `search_github_repos` (mocked HTTP).
- `CHANGELOG.md` and expanded security/deployment documentation (README and SECURITY).

### Changed

- Pinned runtime dependencies in `pyproject.toml` (`google-adk`, `python-dotenv`).
- Contributor install path is `pip install -e ".[dev]"`; `requirements.txt` is a minimal `.` install for Docker.
- Docker image runs as a non-root user and installs the package via `pyproject.toml`.
- LICENSE copyright updated; GitHub URLs point to the canonical repository.

### Fixed

- CI verification import (`age_of_ai_agents` instead of non-existent `agent` module).
