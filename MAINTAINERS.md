# Maintainers: open source and GitHub hygiene

This file is for **people who publish or administer** the repository. Contributors can ignore it unless they are cutting a release or making the repo public.

## Before making the repository public

1. **History and secrets** — Run a secret scan (GitHub does this automatically after push; also search history locally). If anything leaked, **rotate the credential** and rewrite history only with care and team agreement.
2. **Canonical URLs** — Ensure [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [pyproject.toml](pyproject.toml) `[project.urls]`, and [.github/CODEOWNERS](.github/CODEOWNERS) use the **correct GitHub org or username** (replace `madhukoseke` everywhere if the repo lives under another account).
3. **License** — Confirm [LICENSE](LICENSE) names the right copyright holder for your legal situation.

## GitHub settings (manual; not stored in git)

Enable these in **Settings** for the GitHub repository:

| Setting | Recommendation |
|--------|------------------|
| **Branch protection** (`main`) | Require pull request before merge; require status checks (**CI**) to pass; optionally require review from Code Owners. |
| **Dependabot** | Security updates enabled (version updates are configured in [.github/dependabot.yml](.github/dependabot.yml)). |
| **Private vulnerability reporting** | On, so [SECURITY.md](SECURITY.md) advisory links work as intended. |
| **Repository metadata** | Description, website, **Topics** (e.g. `google-adk`, `gemini`, `multi-agent`, `python`) to help discovery. |

## Releases

- Tag versions (`v0.1.0`) that match [CHANGELOG.md](CHANGELOG.md).
- Optional: publish **GitHub Releases** from those tags with short release notes.

## Code owners

[CODEOWNERS](.github/CODEOWNERS) requests review from the listed handle(s) when branch protection requires it. Update paths or `@mentions` when the maintainer team changes.
