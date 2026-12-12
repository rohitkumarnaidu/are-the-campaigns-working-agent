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
(duplicate of `prompt-engineering`), `test-driven-development`,
`systematic-debugging`, and `brainstorming` (load from the system store if a
future turn actually needs them).

## How to use / add

1. Before a task, read the relevant `SKILL.md` above (usually
   `karpathy-guidelines` plus one domain skill).
2. To add a skill later: `npx skills find <query>` → verify installs/source →
   `npx skills add <owner/repo@skill> --copy -y` from the repo root, then add
   a row to the table above explaining why this project needs it.
3. Manually vendored copies (all rows except `sqlite-database-expert`) are
   plain copies listed here; `skills-lock.json` tracks the CLI-installed one.
