# Solution README — Are the Campaigns Working? agent

> Status: skeleton created in Phase 0R (2026-12-13). Filled in per phase as
> code lands; every claim here must grep to real code before packaging.
> This file is the judge entrypoint inside `code.zip` (path: `README.md`).

## What this is

Deterministic campaign-budget allocation agent + evaluator for HackerRank
Orchestrate December 2026. For each of 500 scored requests it recommends
which ad variants to fund, in which eligible scopes, and how to split the
remaining budget — respecting each client's primary metric and secondary
limit, using only evidence available by `as_of`. **Zero LLM calls in the
shipped run** (no API key; advisory seam off by default).

## Prerequisites

- Python **≥ 3.11** (tested on 3.14.10; Windows `py` launcher, or `python3`
  on macOS/Linux)
- **Stdlib only** — no `pip install` step. Clean-room rerun needs no network.

## Run

From the repository root (dataset at `./dataset`):

```powershell
py code/main.py --samples --out output_samples.csv   # 37-sample smoke run
py code/main.py --data-dir dataset --out output.csv  # full 500-case run
```

Clean-room (extracted `code.zip`, `main.py` at root, `dataset/` sibling):

```powershell
py main.py --data-dir dataset --out output.csv
```

Zero-arg defaults equal the explicit paths above (cwd-relative, resolved and
printed at startup). The advisory LLM seam is hard-off: `--llm off` is the
default and a shipped run **refuses-on** (`--llm on` exits 2) — no API key is
used or required. Expected success summary:
`rows=500 llm=off sha256=<hash>`.

## Verify (checker → evaluator → hashes)

```powershell
py code/main.py --data-dir dataset --out output.csv
py code/checker.py --data-dir dataset --out output.csv
py code/evaluation/main.py --data-dir dataset --out output.csv --manifest manifest.json --traces traces.jsonl
(Get-FileHash output.csv -Algorithm SHA256).Hash
py -m unittest discover -s code/tests -v
```

Sampled forms (same flags plus `--samples`; outputs suffixed, never clobber
full-run artifacts):

```powershell
py code/main.py --samples --out output_samples.csv
py code/checker.py --samples --out output_samples.csv
py code/evaluation/main.py --samples --out output_samples.csv --manifest manifest_samples.json --traces traces_samples.jsonl
```

Checker is the blocking deterministic gate (header, coverage, JSON shapes,
eligibility, exact-cent budget reconciliation, secondary-limit status,
evidence-ID resolution). Evaluator writes per-case
Evidence/Reasoning/Decision verdicts to `evaluation/evaluation.md`.
Shipped tests are stdlib `unittest` under `code/tests/`; pytest is dev-only
and never required in the clean room.

## Errors (agent-ready contract)

Failures print `error[<code>] <what>: <path/case> — fix: <exact action>` to
stderr (exit 2 usage/IO, 1 data/checker); tracebacks only under `--debug`.
Checker failures print `<case_id> <field> expected … got …` per line.

| Symptom | Fix |
| --- | --- |
| Missing dataset dir/files | Pass `--data-dir` pointing at the folder containing the 8 `*.sqlite` files + `campaign_briefs/` |
| `output.csv` locked (open in Excel) | Close the file, rerun the same command |
| Python < 3.11 | Upgrade Python; startup check names the required floor |
| Manifest/traces missing for evaluator | Run `main.py` first (writes `manifest.json` + `traces.jsonl`), then evaluator with matching `--manifest`/`--traces` |
| `output.csv` locked (open in Excel) | Close the file, rerun the same command (atomic temp+replace write) |

## Layout (planned, frozen in Phase 0R)

`main.py` CLI/batch loop · `data.py` loaders/cutoff · `metrics.py` ·
`planner.py` · `creative.py` · `comparisons.py` · `serialize.py` ·
`checker.py` · `config.py` · `package.py` · `evaluation/main.py` ·
`tests/` (stdlib `unittest`; pytest dev-only). Run outputs `manifest.json` +
`traces.jsonl` at the repo root; the packager copies traces into the zip at
`evaluation/traces.jsonl`.

## Determinism & reproducibility

Integer cents, frozen JSON separators/key order, sorted allocations, LF/UTF-8
CSV writing; reruns are byte-identical (SHA-256 compared in clean room).
No wall-clock, RNG, or model sampling in the scored path; `llm=off`.

## Limitations (to expand with real failure stories per phase)

- Creative evidence is DB tags/copy/segment metrics — media files are never
  claimed as visually inspected.
- Novel question phrasings outside frozen templates abstain safely
  (unallocated + reason) rather than guessing.
- _(Filled from evaluator failure slices as they are found.)_
