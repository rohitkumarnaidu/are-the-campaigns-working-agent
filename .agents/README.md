# Project-local agent skills

Skills vendored into this repository only (`.agents/skills/`), chosen for this
project: a Python campaign-budget agent over SQLite/CSV evidence, with a
deterministic output contract and an evaluator. They do not replace
`AGENTS.md`, `problem_statement.md`, or `SUBMISSION.md` — if a skill conflicts
with those, the project documents win.

## Skills in this repo

| Skill | Why it is useful here | Source |
| --- | --- | --- |
| `karpathy-guidelines` | Working style for all coding turns: surface assumptions, simplicity first, surgical changes, verifiable goals. `references/examples.md` includes adaptations for this challenge. | Attached files provided by the participant (`SKILL.md`, MIT; `EXAMPLES.md`). Was missing from the system skill stores, so it was installed into this project from those attachments. |
| `sqlite-database-expert` | Project evidence lives in SQLite stores (`case_scopes`, `delivery_report`, `outcome_reports`, …). Query safety, joins, and performance reference. Focus leans desktop/Tauri, so use it as query reference under the problem statement, not as project rules. | Installed with `npx skills add https://github.com/martinholovsky/claude-skills-generator --skill "SQLite Database Expert" --rename sqlite-database-expert --copy -y` (skills.sh, ~3.5K installs, security audits Pass). Tracked in `skills-lock.json`. |
| `python` | Implementation language for `code/` (starter `code/main.py` is currently empty). General Python best practices. | Copied from the system skill store (`~/.agents/skills/python`, Mindrally/skills per its frontmatter). |
| `python-uv` | Reproducible dependency management for scored runs; no global `pip install`. | Copied from the system skill store (`~/.agents/skills/python-uv`, Mindrally/skills). |
| `llm-engineering` | Agent tool design, structured JSON output cells, token budgeting — the full-run `evaluation/usage_report.md` is a required deliverable. | Copied from the system skill store (`~/.agents/skills/llm-engineering`). |
| `prompt-engineering` | Prompts behind creative recommendations and comparison/test proposals, plus evaluator-rubric design. | Copied from the system skill store (`~/.agents/skills/prompt-engineering`). |
| `sql-best-practices` | Safe, correct evidence queries: parameterized `case_id`/`scope_id` lookups, joins by `ad_id`/delivery ID, read-only access to provided stores. | Copied from the system skill store (`~/.agents/skills/sql-best-practices`, Mindrally/skills). |
| `verification-before-completion` | Evidence-before-claims discipline: contract checks, evaluator verdicts, and clean-tree checks before calling a run complete. | Copied from the system skill store (`~/.agents/skills/verification-before-completion`). |
| `agentic-workflows` | Agent architecture patterns with deterministic fallbacks for the planner pipeline. Concise alternative to heavier autonomous-agent blueprints. | Copied from the system skill store (`~/.agents/skills/agentic-workflows`). |
| `llm-evaluation-design` | Designing the evaluator: datasets, judges, metrics, and human-review boundaries for the required per-case verdicts. | Copied from the system skill store (`~/.agents/skills/llm-evaluation-design`). |
| `llm-hallucination-testing` | Claim-to-source checks: creative/metric claims must trace to cited records; unsupported assertions and abstention handling for the evaluator. | Copied from the system skill store (`~/.agents/skills/llm-hallucination-testing`). |
| `prompt-testing` | Prompt regression testing across prompt/model versions, so creative-reasoning prompts stay stable over the 500-case run. | Copied from the system skill store (`~/.agents/skills/prompt-testing`). |
| `context-engineering` | Token budgeting, prompt caching, and context management for batching 500 cases efficiently (shared briefs/scopes) and reporting real costs. | Copied from the system skill store (`~/.agents/skills/context-engineering`). |
| `systematic-debugging` | Reproduce-first bug fixing for data joins, metric math, and output-contract failures instead of guessing fixes. | Copied from the system skill store (`~/.agents/skills/systematic-debugging`). |
| `test-driven-development` | Write the failing contract/evaluator check first, then make it pass — the build order for planner and checker. | Copied from the system skill store (`~/.agents/skills/test-driven-development`). |
| `python-testing` | Pytest practices for the Python implementation and checker tests. | Copied from the system skill store (`~/.agents/skills/python-testing`, Mindrally/skills). |
| `code-documenter` | Solution README/docstrings for `code.zip` (setup + exact run command is a scored code deliverable). | Copied from the system skill store (`~/.agents/skills/code-documenter`). |
| `code-reviewer` | Structured self-review of diffs before committing/packaging: correctness, security issues, smells, maintainability. | Copied from the system skill store (`~/.agents/skills/code-reviewer`). |
| `secrets-exposure-review` | Pre-publication/pre-submission scan discipline: no API keys, credentials, or `.env` values in the public repo or `code.zip`. | Copied from the system skill store (`~/.agents/skills/secrets-exposure-review`). |
| `agent-building` | Blueprint for designing/testing/hardening the campaign agent: typed tool definitions, reasoning loops, error self-healing. Use selectively — stateless batch planner needs no memory tiers by default. | Copied from the system skill store (`~/.agents/skills/agent-building`). |
| `agent-harness` | Evaluator harness: deterministic trajectory recording/replay, mock tool harnesses, regression benchmarks, token-efficiency profiling, judge rubrics for our test suite. | Copied from the system skill store (`~/.agents/skills/agent-harness`). |
| `ai-agents-orchestration` | Supervisor-worker multi-agent architecture, tool routing, and human-approval gates behind our parallel lanes. | Copied from the system skill store (`~/.agents/skills/ai-agents-orchestration`). |
| `dispatching-parallel-agents` | Rules for dispatching 2+ independent tasks without shared state — when parallel lanes are safe vs sequential. | Copied from the system skill store (`~/.agents/skills/dispatching-parallel-agents`). |
| `subagent-driven-development` | Executing `todo.md` phases with independent sub-agent tasks in-session, main agent integrating. | Copied from the system skill store (`~/.agents/skills/subagent-driven-development`). |
| `multi-agent-testing` | Delegation/coordination/conflict/ownership/traceability testing for the parallel lanes. | Copied from the system skill store (`~/.agents/skills/multi-agent-testing`). |
| `agent-tool-testing` | Tool-call contract, failure, and side-effect testing for retrieve/query/inspect tools. | Copied from the system skill store (`~/.agents/skills/agent-tool-testing`). |
| `loop-engineering` | Planner/LLM loop convergence: cycle detection, loop-breaking, circuit breakers, deterministic fallbacks. | Copied from the system skill store (`~/.agents/skills/loop-engineering`). |
| `ai-agent-testing` | Broad agent tests: goals, state, planning, recovery, safety boundaries. | Copied from the system skill store (`~/.agents/skills/ai-agent-testing`). |
| `agent-evals-reinforcement` | Trajectory scoring and prompt/policy optimization loop for improving evaluator pass rates. Advanced — use only if the evaluator loop needs it. | Copied from the system skill store (`~/.agents/skills/agent-evals-reinforcement`). |
| `agent-long-running-testing` | Checkpoint/resume/cancel/duplicate/timeout discipline for the long 500-case scored run. | Copied from the system skill store (`~/.agents/skills/agent-long-running-testing`). |
| `deep-research` | **Standing research method for every conversation.** Citation-tracked multi-source research for competition rules, problem mechanics, architecture, LLM choice, existing applications, evaluator design, and "best approach" questions — evidence-backed reports in `research/` instead of guesses. Load proactively whenever a material question needs more than 1-2 searches, not only when the participant says "deep research". | Copied from the system skill store (`~/.agents/skills/deep-research`), incl. methodology/report-assembly reference files, templates, and validation scripts. Participant-approved exception above the 30 cap (31 total). |

## Standing research rule

`deep-research` is this repo's default method for material questions that
need multi-source evidence: competition rules, problem interpretation,
allocation/metric design, architecture, LLM/Gemini choices, evaluator
science, existing-application comparisons, and production build practices.
Load it in every conversation where such a question appears — do not wait to
be reminded.

- Reports live in `research/<YYYY-MM-DD>_<topic>/` with `report.md` and the
  skill's `sources.jsonl`, `evidence.jsonl`, `claims.jsonl`, and
  `run_manifest.json`; add `blueprint.md` when findings must drive build
  decisions.
- Every load-bearing claim carries a citation to a registered source or a
  reproducible local measurement. No invented numbers, dates, or URLs.
- Research output feeds `todo.md` decisions (and may correct it), but it never
  overrides `problem_statement.md`, `SUBMISSION.md`, or dataset integrity.
- Run rounds in parallel lanes when independent; the main agent integrates,
  validates, and records the outcome in `log.txt`. Ask the participant before
  expensive/long rounds.

## Missing skills: searched and installed

- **`karpathy-guidelines`** — not present in any system skill store checked
  (`~/.agents/skills`, `~/.config/opencode/skills`, `~/.claude/skills`,
  `~/.codex/skills`). Installed into this project from the participant's
  attached `SKILL.md` / `EXAMPLES.md`, with project-specific examples added.
- **SQLite-specific expertise** — only generic SQL skills were present locally.
  Searched with `npx skills find sqlite database`, verified installs/source on
  skills.sh, and installed `sqlite-database-expert` project-locally (command
  in the table above).

No other gaps are being filled blind. If a later task needs, for example,
dedicated multimodal creative inspection, search again then
(`npx skills find <query>`) and vendor only what that task actually uses.

## Deliberately not vendored

Available system-wide, but not useful enough for this project to justify repo
bloat: `xlsx` (this project is CSV/SQLite, not Excel), `prompt-engineer`
(duplicate of `prompt-engineering`), `agent-loop-testing` (duplicate coverage
from `loop-engineering` + `agent-harness` at the 30-skill cap),
`token-optimization` (duplicate of `context-engineering`
for this batch use case; its focus is large-document extraction),
`security-best-practices` (its references target Django/FastAPI/Flask/JS web
frameworks, not this Python batch agent; `secrets-exposure-review` covers the
packaging need), and `brainstorming` (load from the system store if a future
turn actually needs it). This folder is capped at 30 skills with one
participant-approved exception (`deep-research`, 31 total): replace an
existing skill rather than adding any other beyond the cap. No multimodal/vision skill exists in the system
store; creative inspection for this project uses the ads/media tags and video
segment metrics in the provided SQLite stores.

## How to use / add

1. Before a task, read the relevant `SKILL.md` above (usually
   `karpathy-guidelines` plus one domain skill).
2. To add a skill later: `npx skills find <query>` → verify installs/source →
   `npx skills add <owner/repo@skill> --copy -y` from the repo root, then add
   a row to the table above explaining why this project needs it.
3. Manually vendored copies (all rows except `sqlite-database-expert`) are
   plain copies listed here; `skills-lock.json` tracks the CLI-installed one.
