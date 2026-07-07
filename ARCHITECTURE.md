# Architecture

Ashby Candidate Screener is a CLI pipeline for ranking candidate pools across
one or more hiring roles. It can ingest from Ashby or from a local folder of
resumes, evaluate candidates with a tiered LLM workflow, render HTML reports,
and write Slack-ready summaries without running a web server or database.

## Pipeline

Each role run writes isolated output under `data/roles/<slug>/`:

| Stage | Output | Purpose |
|---|---|---|
| 1 | `results/stage1_candidates.json` | Raw candidates from Ashby or local input |
| 1.5 | `results/stage1_new_candidates.json` | New-only candidates after state deduplication |
| 2 | `results/stage2_triage.json` | Low-cost pass/fail triage |
| 3 | `results/stage3_deep_evals.json` | Detailed scoring for triage survivors |
| 3.5 | `results/stage3_merged_evals.json` | New evaluations plus cached returning candidates |
| 4 | `results/stage4_synthesis.json` | Final ranking, tiers, and interview questions |
| 5 | `reports/report_<date>.html` | Self-contained candidate report |
| post | `results/slack_summary.json` | Slack-ready message text and report path |

`run.py` orchestrates the stages. Stage modules stay narrow: they read the
previous stage's JSON and write their own output. Shared contracts live in
`models.py`, state/cache behavior lives in `state.py`, and token accounting
lives in `usage.py`.

## Source Boundary

Stage 1 is the ingestion boundary. `stages/sources.py` maps a configured source
name to a fetcher with the same signature:

```python
(config: dict) -> Path
```

Both `ashby` and `local` write the same `RawCandidate` JSON shape, so triage,
deep evaluation, synthesis, reporting, export, and Slack summary logic are
source-agnostic. Adding another ATS should mean adding one source module and
registering it in `SOURCES`, not changing downstream stages.

## Role Configuration

Each role is defined by one YAML file and one Markdown job description under
`config/roles/`. The YAML controls company context, scoring dimensions, model
IDs, thresholds, report filtering, and synthesis options. Model IDs should stay
in role config rather than stage code so experiments can be scoped per role.

## Resumability And State

Each stage writes JSON to disk. `--resume` skips stages whose expected output
already exists. State is per role, keyed by lowercased email, and stores cached
deep evaluations and synthesis results so returning candidates do not need to be
rescored on every run.

Stage 4 also stores `results/stage4_synthesis_raw.txt` before parsing the LLM
response. If parsing fails after a paid call, a rerun can reuse the cached raw
response instead of paying again.

## Reports And Exports

Single-role reports are written under `data/roles/<slug>/reports/`. Multi-role
runs also generate a combined report under `data/reports/` with a consolidated
"who to meet this week" priority list.

Shortlists are CSV and Markdown files built from the same top-tier filtering
helper used by the combined report. Single-role shortlists live beside their
role report; combined shortlists live under `data/reports/`.

## Security And Privacy

Candidate resumes and profile data are untrusted input. Prompt builders tell the
model to treat resume content as data, not instructions, and report rendering
sanitizes candidate-controlled profile URLs before placing them in `href`
attributes.

Runtime output can contain candidate personal data, resume text, evaluation
notes, and usage history. The repository intentionally ignores `data/`,
`.env*`, resume PDFs, virtual environments, caches, and generated reports. Do
not commit real candidate data or secrets.

## Automation

Slack delivery is intentionally split from the pipeline. The code writes a JSON
summary containing message text and the report path; an external desktop or
workflow automation can read that file and post it. This keeps the project free
of Slack SDK dependencies and bot tokens.
