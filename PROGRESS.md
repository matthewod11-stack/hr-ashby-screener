# Progress - Ashby Candidate Screener

## 2026-07-07 - Portfolio hardening pass

- Added `ARCHITECTURE.md` as the public architecture and stage-contract doc, then updated `README.md` to link there instead of the agent-oriented `CLAUDE.md`.
- Added README data/privacy guidance for real candidate resumes, Anthropic processing, local PII-bearing outputs, and gitignored runtime artifacts.
- Fixed stale Slack summary path docs and wired multi-role runs to generate the combined Slack summary at `data/results/slack_summary.json`.
- Added focused regression coverage for Slack summary output paths, report URL sanitization, LLM response parsers, and synthesis raw-response fallback plus overflow handling.
- Added lightweight `pyproject.toml` Ruff defaults without changing runtime or dev dependency installation.
- Verified with `pytest --tb=no -q` (`34 passed`) and `python run.py --demo`.

Next session should:

- Decide whether to keep `CLAUDE.md` public as-is or reduce it to a thin pointer to `ARCHITECTURE.md` plus private agent conventions.
- Consider adding `ruff` to `requirements-dev.txt` and CI once the codebase is lint-clean.
