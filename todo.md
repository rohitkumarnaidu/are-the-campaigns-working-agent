# TODO — Are the Campaigns Working? (December 2026 Orchestrate)

Challenge: https://www.hackerrank.com/contests/hackerrank-orchestrate-december26/challenges/are-the-campaigns-working

**Deadlines (live MCP + Knowledge Base):**
- Submission ends: **2026-12-13 12:30 UTC = 18:00 IST**
- AI interview closes: **2026-12-13 13:30 UTC = 19:00 IST** (interview ~30 min — single UTC timeline: candidate ready by **09:30 UTC**, finalize by **11:00 UTC**, interview immediately after, complete by 13:30 UTC with buffer)
- Results: 2026-12-15

**Decisions recorded (participant, 2026-12-12):**
- Runtime: **Deterministic-first** (supersedes earlier hybrid note, 2026-12-13 deep-research scoping) — no LLM API key is available, so the shipped agent is fully deterministic Python/SQL; any LLM integration exists only as an off-by-default interface stub (never called in the scored run), and the usage report will honestly state zero model calls. See `research/2026-12-13_campaigns-agent/report.md` Finding 3.
- **Gemini/LLM production boundary (decided 2026-12-13):** even if a Gemini (or any LLM) API becomes available, it is **never the decider/allocator**. Deterministic code owns retrieval, metric math, eligibility/cutoff/caps, allocation amounts, serialization, and checker verdicts. An LLM may only act as a bounded advisory adapter behind an off-by-default flag — novel-phrasing subtype classification (strict enum schema), creative semantic tags, rationale paraphrase from fact slots, proposed-test wording — with every output schema-validated, ID/number allow-list checked against the fact set, content-hash cached, token/cost logged per call, and deterministic fallback on any mismatch. Activation requires shadow-mode calibration on the 37 samples showing measurable gain over the deterministic baseline; judge-style use stays offline/advisory (swap-order + κ calibration) and can never override the checker or change an allocation.
- **Architecture target (participant decision 2026-12-13, best-solution/not-shortcut):** production target = multi-model advisory orchestration as a documented post-lock roadmap; **shipped scored build = deterministic core + observable routing traces + one thin advisory seam (off, zero calls)**. Full router/cache/ledger/pricing/calibration machinery is deferred until an API key exists **and** a zero-LLM baseline-table row passes its activation threshold — untestable machinery is not production-grade, it is interview liability (autoplan uc1).
- **Sequencing (participant decision): spec-freeze-first** with protections — G0R timeboxed to ≤60 minutes, recorded defaults freeze automatically at expiry (field-level contract table excepted: it must complete), and the first coding deliverable after G0R is the thinnest end-to-end slice (checkpoint-first *within* the build).
- **Confirmations (participant decision): both, based on the work** — routine phase gates are evidence-delegated to the main agent (batch waiver today, recorded here + AGENTS.md deadline exception); participant still confirms ★ Phase-0R decisions, packaging/valid-checkpoint upload, final upload, finalization, and any red-gate waiver.
- **Agent-ness (participant decision, best-to-win):** Phase 1 includes observable routing traces — per case: trigger features → tools called → planner branch (deterministic, traced) — so the system legibly routes like an agent instead of reading as a flat script.
- **Autoplan gate decisions (participant, 2026-12-13):** UC1 G0R — one-line defaults recorded below + field-level contract completes before Phase 2 serializer (60-min box, defaults-on-expiry otherwise); UC2 checkpoint — **checkpoint-grade bundle** defined as sample-mode G4 + clean-room subprocess proof of all three tools, proven early (upload still waits for G6 candidate); UC3 scope cuts — invented-ID seam fixture deferred post-lock, checker-code mutants non-gating dev-only, resume/cache conditional on measured trigger; UC4 tests — shipped stdlib `unittest`, pytest dev-only. DX defaults: zero-arg defaults equal decided paths, Python floor ≥3.11 (tested 3.14.10).
- Pace: **full-day sprint** today.
- Priority: **valid submission checkpoint AND quality, in parallel lanes** — a complete valid set is checkpointed early, quality lanes keep improving and replace files before final submission. Multiple sub-agents in parallel wherever work is independent (see Parallel map). Final submission still requires exact-file review + a new explicit participant confirmation.

**How to use this file:** every conversation starts by reading the current
phase and last gate here, and ends by updating checkboxes. Routine phase gates
advance on executed evidence under the dated 2026-12-13 exception recorded in
AGENTS.md; the main agent reports that evidence in the log. Participant
confirmation remains required for ★ Phase-0R decisions, packaging/valid-
checkpoint upload, final upload, finalization, and any red-gate waiver. See
AGENTS.md → "Every-conversation protocol".

Status key: `[ ]` todo · `[~]` in progress · `[x]` done with evidence noted.

---

## Current snapshot (2026-12-13)

- [x] Repo setup: own public repo `are-the-campaigns-working-agent`, branch `main`, pushed clean
- [x] Project `.agents/skills/` (31 skills incl. approved `deep-research` exception) + index; `AGENTS.md` rewritten; `log.txt` transcript running every turn
- [x] Problem statement read end-to-end; dataset inventory taken (tables/rows/columns below)
- [x] **Deep research complete** — 5 parallel lanes synthesized in `research/2026-12-13_campaigns-agent/report.md` (58 sources, 55 evidence rows, validators passed). Key proven facts: cutoff = latest `reported_on <= as_of`; budget identity holds 37/37 samples; allocation subtypes + cap formula validated on samples.
- [~] **Solution deep-dive research drafted; claim-support gate open** — lane analyses A–E, `report.md`, `blueprint.md`, and JSONL artifacts exist under `research/2026-12-13_solution-deep-dive/`. Structure validation passes and URL checks passed for 60/72 references; the latest lexical claim run marked 119 factual claims unsupported and 7 partial/review, so manual citation/evidence repair remains before calling this round fully verified. Do not treat the advisory local citation checks as a clean gate.
- [ ] **Phase 0R next** — spec freeze (allocation/cutoff/metric/entrypoint/trace/manifest/evaluator design) before coding. No solution code written yet (`code/main.py` and `code/evaluation/*` are still 0-byte starters).

Dataset inventory (verified): `case_scopes` 1239 rows · `ad_limits` 792 · `ads` 221 · `delivery_report` 2155 · `outcome_reports` 4571 · `secondary_reports` 2193 · `ab_tests` 210 · `video_segment_metrics` 594 (one table per SQLite file). Requests: scored 500 rows, samples 37 rows; columns include `case_id, campaign_id, question, as_of, decision_deadline, budget_usd, objective, success_event, outcome_value_usd, incentive_cost_usd, secondary_metric, secondary_operator, secondary_limit_pct`. Sample output: 37 rows, exact output columns. Template `dataset/output.csv`: header only.

---

## Requirements traceability (planning-skill checkpoint, adapted)

Source spec = `problem_statement.md` + `SUBMISSION.md`. Every requirement maps to a phase below; coverage must stay 100% before building proceeds past a gate.

| REQ | Requirement | Phases |
|---|---|---|
| REQ-001 | Agent tools: retrieve brief, query performance, inspect creatives; turn evidence into a plan | 1, 2, 3 |
| REQ-002 | Comparisons: completed A/B use both arms; proposed tests state arms/fixed/decision rule; test cost (both arms + fees) vs leftover budget; timing incl. delivery+reporting; `unallocated` from rollout only | 3, 4 |
| REQ-003 | Creative↔placement: cite exact timestamp / image detail / copy line; video windows from original start; segment evidence supports test choice, outcomes decide funding | 3 |
| REQ-004 | Peers/new creatives: peer benchmark only when goal/audience/window comparable; new-creative requests get a usable brief grounded in evidence | 3 |
| REQ-005 | Inputs ID flow (`case_id`→scopes, `scope_id`→deliveries, `campaign_id`→brief; `ad_id` catalog join; delivery-ID report matching); `dataset/` intact | 0, 1 |
| REQ-006 | Output contract: exact header, one row per scored case, `_json` arrays, compact single-line JSON, UTF-8/LF, `null` vs `0` | 2, 4, 6 |
| REQ-007 | `output.csv` generated by running the solution — never hand-edited; fix solution/writer and rerun | 2, 6 |
| REQ-008 | Evaluator: per-case Evidence/Reasoning/Decision verdicts (500) in `evaluation/evaluation.md` inside `code.zip`; develop checks on samples first | 5 |
| REQ-009 | `evaluation/usage_report.md` from the exact final run: providers/models, call counts, in/out tokens, totals + per-request averages, costs; no secrets | 6 |
| REQ-010 | `code.zip`: runnable agent+evaluator+prompts+deps+README (setup + one reproduce command), fresh archive, inspected + clean-extract rerun; exclude dataset/venv/caches/secrets/.git | 7 |
| REQ-011 | `chat_transcript.zip`: root `log.txt` + `agent-trace.zip`; traces from finished sessions, sanitized, listed/verified | 7 |
| REQ-012 | Upload (browser or MCP) → validate → exact-file final review → explicit confirmation → finalize → AI interview before deadline | 8 |
| REQ-013 | Scored per-case traces (JSONL from first run) + run manifest reconciling output.csv ↔ evaluator ↔ usage report ↔ code.zip (same run_id + output SHA-256) | 1, 6, 7 |
| REQ-014 | Determinism + entrypoint contract: integer cents, frozen ordering/JSON/CSV writing, documented `--data-dir/--out` layout, byte-identical clean-room rerun | 0, 1, 2, 6, 7 |
| REQ-015 | Long-run safety for the 500-case run: per-case exception isolation, atomic writes, progress logging, resume skipping identical-hash completed cases | 1, 2, 6 |

| REQ-016 | Advisory seam: one thin off-by-default protocol, zero-call assertion in traces; multi-model orchestrator machinery deferred post-lock behind baseline-table activation gates | 0R, 3 |
| REQ-017 | Checkpoint packaging at G6: manifest-bound valid checkpoint (hashes recorded) before quality hardening continues | 6, 7 |
| REQ-018 | Timed mock interview completed by the 09:30 UTC candidate target; constants greppable between code, README, and log | 5, 8 |

Coverage check: 18/18 requirements mapped (100%, as amended after deep-research + autoplan reviews). Orphans: none — lanes like interview prep (Phase 8) and the early valid-checkpoint trace to REQ-012/017/018.

---

## Phase 0R — Spec freeze (replaces Phase 0) `[S gate → G0R]`

Research-proven facts to encode (from `research/2026-12-13_campaigns-agent/report.md` Finding 2 — do not re-derive):
- [x] Cutoff: latest `reported_on <= as_of` per (delivery, stage/event) and (delivery, metric); `settles_on` non-null ⇔ pending (null value); snapshots supersede, never sum/max. Validated 270/270 sample DM entries.
- [x] Budget identity `allocations + unallocated = budget_usd` (37/37 samples); cap = min(scope cap remaining aggregate, latest-effective ad-limit, remaining budget) validated 59/59.
- [x] Funding gate empirical: **all 59 funded sample allocations are primary-confirmed + secondary-confirmed + `meets_limit=true`** — default rule: fund only confirmed+meets candidates.
- [x] DM emitted for every candidate in eligible scopes; primary = outcome-stage `success_event` exact; secondary = exact request metric name + operator (incl. 10 scored `>=`).

Decisions/spec tables still to freeze (participant input needed where marked ★):
- [x] **DECIDED (production default): allocation tie-break** — primary asc → `scope_id` asc → `ad_variant_id` asc. Rationale: total deterministic order, byte-identical reruns, interview-defensible; samples contain only 1 tie group (both tied candidates unfunded), so no empirical rule exists to learn — do not add tuned secondary-margin weights without sample evidence.
- [x] **DECIDED (production default): `fits_deadline`** — omit the field unless the question states a result date (conditional-field discipline, no invented precision); for dated cases, estimate feasibility from observed lags (delivery→outcome reported lag + secondary window/settle lag, per Phase 0R lag table) and emit the boolean only then.
- [x] **DECIDED (production default): zero-outcome candidates by objective** — `cost_per_outcome`: `value=null, status=unavailable`, excluded from funding (cannot rank, never divide by zero); `max_confirmed_outcomes`: value `0` confirmed/rankable-last (projection floors to 0 → no positive block); `net_value`: computed net is negative at qo=0 → never funded while rule requires positive block/net. Pending (`null` value with settle date) remains distinct from confirmed zero everywhere.
- [ ] `varied`/`held_fixed` distillation rule from A/B prose (keyword-template extraction vs. prose fragments), validated on the 2 analyzed samples.
- [ ] Signed-slot subtype probe (case_433/426 family): identify slot source before coding that branch.
- [ ] Language-detection rule (copy text heuristic; scope `language` field is structured, ad copy is not).
- [ ] Field-level contract table from `dataset/output_json.md` (required/optional/enum/nullability/conditional fields, extra-field policy) — becomes checker spec.
- [x] **DECIDED (production default): entrypoint contract** — stdlib-only (no pip installs in clean room), documented Windows command `py code/main.py --data-dir dataset --out output.csv`, explicit paths resolved and printed at startup. *Confirmed on this box 2026-12-12:* `py`, `py -3`, and `python` all report Python 3.14.10; solution README records tested version and stdlib-only dependency statement.
- [ ] **Dual invocation forms (freeze):** repo form above; clean-room form `py main.py --data-dir dataset --out output.csv` with `dataset/` as sibling of extracted `main.py`; zero-arg defaults equal the decided paths (relative cwd, resolved+printed); `--samples` smoke mode on main/checker/evaluator (input `sample_marketing_requests.csv` in `--data-dir`, otherwise identical flags); Python floor ≥3.11 with friendly startup version check (tested 3.14.10)
- [ ] **Error contract (freeze):** failures → stderr `error[<code>] <what>: <path/case> — fix: <exact action>`, exit 2 usage/IO, 1 data/checker; traceback only under `--debug`; success → one stdout summary (`rows=… llm=off sha256=…`); checker failures `<case_id> <field> expected … got …` per line; SQLite read-only URI via `Path.resolve().as_uri() + "?mode=ro"` (spaced-path safe, test on this checkout path)
- [ ] **Determinism spec (freeze one paragraph):** money as integer cents via `Decimal(str(x)).quantize(Decimal('0.01'), ROUND_HALF_UP)` → int cents; emitted amounts int dollars if integral else 2dp number; JSON `separators=(',',':')`, `ensure_ascii=False`, fixed insertion key order matching sample shapes; explicit sort for allocations/evidence/DM arrays; CSV `newline=''`, `lineterminator='\n'`, UTF-8; reconciliation tolerance exactly 0 cents; `.gitattributes` for LF where apt
- [ ] **Per-source cutoff table (freeze):** deliveries `delivery_date <= as_of`; outcome/secondary latest `reported_on <= as_of`; ad-limits dual gate `effective_on <= as_of AND reported_on <= as_of` with selection ORDER BY (latest effective, then latest reported); A/B `reported_on`, video segments `reported_on`; briefs/media dateless; one shared pure cutoff/selection module consumed by planner/checker/evaluator
- [ ] **Allocation spec completion:** uncapped scopes (80 eligible NULL-cap) = min(remaining budget) only; `remaining_capacity` (18 rows) caps projected outcomes/block eligibility incl. zero-capacity blockers; peer ads never fundable (not in case scopes); `fits_deadline` emitted **only** when question text states a result date (the CSV `decision_deadline` column present on 500/500 is *not* that trigger) with lag estimator named
- [ ] **Zero-LLM baseline table (freeze):** per advisory task — deterministic baseline × gold source (37 samples/worked plans) × metric × activation threshold × verdict (`UNKNOWN = off` today for every row); single advisory protocol stub replaces three planned stubs behind this table
- [ ] **Config home + manifest fields (freeze):** `code/config.py` single constants home; manifest records config SHA-256 + `sys.version` + canonical argv + `llm=off` + HEAD + dataset/output hashes; trace path `evaluation/traces.jsonl` inside zip (repo path `code/evaluation/traces.jsonl`)
- [ ] Trace JSONL + run-manifest schemas (run_id, hashes, counters) written from first run.
- [ ] Evaluator verdict taxonomy freeze (PASS/FAIL/INDETERMINATE/SUBOPTIMAL + reason codes, precedence) per `evaluation_rules.md`.
- [ ] Module layout + lane owners freeze (`code/tests/` inside zip; single owner for `code/evaluation/main.py`).
- [x] **DECIDED one-line defaults for remaining freeze items (UC1):** `varied`/`held_fixed` = keyword-template extraction grammar over census prose families, multi-change ⇒ multiple varied + no isolated credit (no abstain); signed-slot subtype = probe in Phase 0R, fallback **defer branch** (documented abstain/unallocated path, no guessed amounts); language = bounded trigger only (question asks language comparison; scope language vs copy script-range + frozen keyword set in `config.py`, else no claim); trace/manifest = minimal schemas ship (trace: case_id, trigger features, tool calls+IDs, evidence IDs, metrics/caps cents, allocation, exception, `advisory_calls=0`; manifest: run_id deterministic hash, timestamp informational, argv, HEAD, config SHA-256, Python version, `llm=off`, dataset/output SHA-256, row count); module layout = `main.py` (CLI), `data.py` (own loaders per tool), `core.py` (shared pure cutoff/metrics/caps, no I/O), `planner.py`, `creative.py`, `comparisons.py`, `serialize.py`, `checker.py`, `config.py`, `trace.py`, `package.py`, `evaluation/main.py` (bootstrap via `Path(__file__)` parent insertion; subprocess-tested)
- [x] **DECIDED checkpoint-grade bundle (UC2):** sample-mode G4 pass + clean-room subprocess proof of all three tools (main/checker/evaluator) from extracted layout — proven early in build; **upload still waits** until G6 candidate package. No uploadable fallback is claimed before that bundle passes.
- [ ] Artifact path/mode table (freeze): owner × repo path × zip path × samples path for `manifest.json` (root `manifest.json` → zip manifest record), `traces.jsonl` (root run output → zip `evaluation/traces.jsonl` via packager copy), `evaluation.md`, `usage_report.md`; samples mode derives suffixed paths from `--out`/`--samples` and must never clobber full-run artifacts (integration check: samples smoke after full run leaves full hashes untouched)

**Gate G0R — go to Phase 1 only when:** spec tables above are written; **every sample of every subtype reproduced** (34 cost / 2 net / 1 max — not ≥3 arbitrary); ★ decisions answered or defaults explicitly accepted by participant. **Timebox ≤60 minutes:** recorded defaults freeze automatically at expiry (field-level contract table excepted — it must complete before Phase 4). *Check:* participant can explain ID flow + funding gate in their own words.

### Production non-negotiables from research (2026-12-13 — carry into every phase)

- **Spec freeze before coding:** allocation subtypes, cutoff table, caps, entrypoint contract (Phase 0R above) — no code against unstated rules.
- **Funding gate:** fund only confirmed-primary + confirmed-secondary + `meets_limit=true` candidates (59/59 funded samples); everything else stays unallocated with a named reason.
- **Checker teeth + semantic agreement:** checker-green alone never proves correctness — mutant table must go red on broken fixtures, and samples must pass semantic agreement vs. worked plans.
- **Manifest + traces from run #1:** every artifact (output, evaluator, usage report, zip) reconciles to one run_id/output hash; reruns byte-identical (SHA-256), packaging via scripted allowlist with clean-room proof and two-pass transcript export.
- **Interview constants:** every threshold, operator, ordering, and formula in code must be personally explainable by the participant — README/code/log must agree exactly.
- **Clock:** candidate ready by 09:30 UTC → finalize by 11:00 UTC → interview complete by 13:30 UTC. Research is done; the remaining window is build time.

## Phase 1 — Deterministic tools core `[S gate → G1]` · Lane A leads, B/C parallel

- [ ] Read-only SQLite access (URI `mode=ro`), parameterized queries only
- [ ] CLI skeleton first deliverable: `--help`, zero-arg defaults, resolved-path printing, friendly missing-dir/version errors (error contract above), `--samples` mode wired end-to-end
- [ ] Lookup tools: `brief(campaign_id)` via scanned `*.md` index parsing the Campaign ID line (files are brand slugs; fail-fast on duplicate/missing), `scopes(case_id)`, `ad_limits(scope_id, ad_id, as_of)`, `deliveries(scope_id)`, `ads(ad_id)`, outcome/secondary reports by `delivery_id` + frozen cutoff table; load-once in-memory indexes + dataset-hash assertion at startup (budgets: samples <10s, full <120s on dev box)
- [ ] Routing traces (uc4): per-case trace fields record trigger features → tools called (with params/IDs) → planner branch taken; routing is deterministic code, traced per case
- [ ] [P-B] Contract checker skeleton (Phase 4 detail) against sample output shape
- [ ] [P-C] Evaluator skeleton: verdict template per case (Evidence/Reasoning/Decision + reason)

**Gate G1:** tools return the hand-traced records for the 3 G0 sample cases AND CLI skeleton subprocess checks pass (`--help` output, missing-`--data-dir` error text/exit code, zero-arg run, spaced-path SQLite URI on this checkout path) — *check:* script output diffed against manual SQL spot-checks, counts match; subprocess invocations of all three documented commands from repo root.

## Phase 2 — Planner v1 (deterministic) on samples `[S gate → G2]` · Lane A

- [ ] Metric math from the right records: primary cost/outcome per `success_event`, secondary status vs limit, pending (`null`) vs measured zero handling
- [ ] Allocation (per-objective ranking frozen): `cost_per_outcome` rank primary **asc**; `net_value` rank net-per-dollar **desc** (report total net); `max_confirmed_outcomes` rank projected outcomes **desc**; then `scope_id` ↑ → `ad_variant_id` ↑ tie-break; greedy fill decrementing scope-aggregate cap, latest-effective ad-limit, and `remaining_capacity` projection cap; remainder → `unallocated_budget_usd` in integer cents; block subtypes single-winner-or-nothing; forecasts/uncertainty only where the request asks
- [ ] Row writer: exact header, compact single-line JSON arrays, UTF-8/LF via `open(..., newline='', encoding='utf-8')` + `lineterminator='\n'`; frozen commands — repo: `py code/main.py --data-dir dataset --out output.csv`, samples smoke: `py code/main.py --samples --out output_samples.csv`, clean-room: `py main.py --data-dir dataset --out output.csv` (sibling dataset layout)
- [ ] [P-D] Rationale + evidence-ref generation from retrieved record IDs (no freehand claims)

**Gate G2:** 37/37 sample rows pass contract checker **AND** semantic agreement report vs worked plans (amounts at **0-cent tolerance**, unallocated, `meets_limit` exact, comparison status exact, evidence-ID subsets, text-field fact slots/citations) with participant-reviewed exceptions; slice table by objective/operator (scored `>=` ×10 and net/max subtypes have thin sample cover — hand-trace ≥1 scored diagnostic per rare combination); clean-room sample smoke test (all three tools subprocess) hash-stable across 2 runs; runtime extrapolated (median per-case excl. load ×500 + load) fits timeline — *check:* checker + agreement outputs in log.

## Phase 3 — Creatives & comparisons (deterministic) + LLM seam stub `[S gate → G3]` · Lanes A+D parallel

- [ ] Creative inspection: copy/CTA text, image/video tags + `media/` path; cite exact copy line / image detail / timestamp window (bounds from original video start)
- [ ] Completed A/B: both arms explained (changed element, held-fixed, both metrics, plan impact); credit isolated element only when truly isolated; language checks both copy language and audience setting
- [ ] Proposed tests: arms, held-fixed, decision rule on primary+secondary, cost = both arms + fees vs. post-rollout leftover, timing = delivery + reporting when a date is given
- [ ] Peer handling: comparability test (goal/audience/window) before any benchmark claim; new-creative briefs (scene/headline/CTA) grounded in cited evidence
- [ ] Deterministic creative extraction (Lane D reassigned): copy/CTA text, tags, segment windows, per-100-playback CTA arithmetic; citation granularity = exact copy substring / segment window / image-detail tag present in DB — never claim a media file was viewed. Language claims only on the bounded trigger (question asks language comparison; scope language vs copy script-range + frozen keyword set, else no claim)
- [ ] Single advisory seam stub only (collapsed from three protocols): one `advisory(task, payload) -> None` function + task enum + per-task schema, flag hard-off named `--llm off` (default; shipped run refuses-on), shipped test = `--llm on` refuses (exit 2) + zero-call trace assertion (invented-ID fallback fixture deferred post-lock with seam machinery, per UC3). Multi-model routing/cache/ledger/pricing/calibration machinery is **post-lock roadmap**, activated only per baseline-table thresholds

**Gate G3:** every creative/comparison claim in sample rows traces to a cited record (spot-check by evaluator lane); test-cost arithmetic verified on samples that specify prices/dates; seam verified never called in default run (zero model calls in trace counters; `--llm on` refuses exit 2).

## Phase 4 — Contract checker + stdlib tests `[S gate → G4]` · Lane B (parallel from Phase 1)

- [ ] Checker asserts: exact header; parsed-record count = scored requests; every `case_id` exactly once; JSON parses as arrays of objects per frozen field-level schema (enums/nullability/conditional fields/extra-field policy); compact single-line cells; UTF-8/LF; allocations reference real eligible ad/scope IDs; exact-cent budget reconciliation (tolerance 0); secondary-limit status recomputed; evidence IDs resolve, belong to case chain, and are by-cutoff (checker layer — semantic support is evaluator's layer)
- [ ] Stdlib `unittest` suite (run: `py -m unittest discover -s code/tests -v`; pytest dev-only optional, never judge/clean-room path) incl. *checker-teeth tests*: full mutant table must go red — bad header, duplicate/missing case, broken/pretty JSON, over-budget by $0.01, ineligible/other-case scope, cap breach by date, invented ID, real-but-wrong-case ID, post-`as_of` report, pending `null→0`, flipped `meets_limit`/operator, boundary `==limit` and `==as_of`, test-cost leaked into unallocated, fabricated timestamp/copy line. Checker-code mutants (flip `<=`→`<` etc.) are **non-gating dev-only** hardening after checkpoint (UC3 cut)
- [ ] `python-testing` + `test-driven-development` skills loaded; systematic-debugging on any red that should be green

Canonical verify block (shared `--data-dir`/`--out` on all three tools; evaluator additionally `--manifest`/`--traces`; shipped tests use stdlib `unittest` — pytest allowed dev-only, never on the judge/clean-room path):

```powershell
py code/main.py --data-dir dataset --out output.csv
py code/checker.py --data-dir dataset --out output.csv
py code/evaluation/main.py --data-dir dataset --out output.csv --manifest manifest.json --traces traces.jsonl
(Get-FileHash output.csv -Algorithm SHA256).Hash
py -m unittest discover -s code/tests -v
```

Sampled verify forms (identical flags, `--samples` switches inputs to `sample_marketing_requests.csv` and outputs to suffixed paths — must never clobber full-run manifest/traces/reports):

```powershell
py code/main.py --samples --out output_samples.csv
py code/checker.py --samples --out output_samples.csv
py code/evaluation/main.py --samples --out output_samples.csv --manifest manifest_samples.json --traces traces_samples.jsonl
```

**Gate G4:** checker green on samples AND red on every mutant fixture (survivors listed individually) AND a decision-wrong-but-contract-valid fixture passes checker but fails evaluator — *check:* test output in log. A checker that never fails is not done.

## Phase 5 — Evaluator `[S gate → G5]` · Lane C (parallel from Phase 3)

- [ ] Per-case verdicts: Evidence / Reasoning / Decision with frozen taxonomy (`PASS/FAIL/INDETERMINATE/SUBOPTIMAL` + reason codes + precedence), reasons + relevant steps → `code/evaluation/evaluation.md` (500 verdicts at full run); evaluator recomputes metrics/cutoffs/caps independently (separate query paths where feasible)
- [ ] Aggregate metrics by axis, reason code, objective, secondary operator, campaign, and question features (test price/deadline, peer, video, pending); claim-support rate from atomic-claim decomposition; fix agent/checker and **rerun**, never patch output rows
- [ ] [P-E] Interview-defense notes → named file `interview_defense.md` (repo root) drafted from real failures/limitations found (feeds Phase 8)

**Gate G5:** 500/500 verdicts present at full run; flaw-injection fixtures fail on the correct axis/reason AND all 37 worked samples pass without unjustified FAIL (no rubber-stamp either direction); slice aggregates by objective/operator/campaign/question-features reviewed; **timed mock interview completed by the 09:30 UTC candidate target** with constants greppable between code, `code/README.md`, and `log.txt`.

## Phase 6 — Full 500 run + usage report `[S gate → G6]` · Lane A main, others verify

- [ ] Run the full scored set deterministically (per-case exception isolation, atomic temp+`os.replace` writes, progress per 50; resume/content-hash caching added **only** if G2 extrapolated runtime exceeds 10 minutes or a crash is observed — trigger recorded in log); finalize run manifest (run_id, UTC timestamp, command/argv, HEAD, config SHA-256, Python version, `llm=off`, dataset/output SHA-256, row count, model counters = explicit zero)
- [ ] `evaluation/usage_report.md` rendered **from the manifest**: provider/model = none, calls/tokens/cost = 0 with per-request averages 0, deterministic runtime/environment, run_id + output hash reconciliation
- [ ] Re-run checker + evaluator + determinism rerun (SHA-256 identical) on the final `output.csv`; live MCP `validate_orchestrate_submission` read-back

**Gate G6:** checker fully green on 500; evaluator complete; usage report reconciles to manifest run_id/output hash; rerun hash-identical. Internal target: candidate ready by **09:30 UTC** (≥3h before submission close).

## Phase 7 — Package `[S gate → G7]` · Lane E (only on explicit preparation request)

- [ ] Valid-checkpoint rule: as soon as a *complete* set passes G4/G6 checks, package it as the checkpoint submission (upload replaces later; finalization is what locks)
- [ ] `code.zip`: scripted allowlist packager `code/package.py` (Python `zipfile`, the only packaging recipe — manual `Compress-Archive`/shell zip recipes superseded) from clean `submission-stage/` built only from tracked `code/` contents (clean `git status` + HEAD recorded in manifest); fresh ZIP (move old aside); include solution README (setup + one reproduce command + comparisons/evaluator explanation + "fully deterministic, zero model calls/costs" reproducibility statement), dependency manifest (stdlib-only statement or pins), both evaluation reports, scored traces JSONL; exclude dataset, venv, caches, `.git`, secrets, nested zips; assert member sizes ≤52,428,800 bytes/slot
- [ ] Clean-room test: extract ZIP to a fresh dir *outside* the repo, supply dataset only at the documented layout location, run documented command from extracted root, confirm regenerated CSV is **SHA-256-identical** to submitted `output.csv` and checker-green
- [ ] `chat_transcript.zip` (**freeze-point plan, decided**): freeze transcript at **10:30 UTC** — final pre-freeze `log.txt` entry states the freeze time and that packaging/upload/finalize steps postdate the submitted archive (recorded in the continuing public repo log after submission; do not chase a re-export loop past finalize, which would invalidate exact-file review); export traces per `agent_trace_instructions.md` (OpenCode: `opencode session export <id>`, sanitize if supported), build `agent-trace.zip` then outer zip with `log.txt` at root via `py -m zipfile`; list + open-verify both; redact any upload URLs/secrets from staged copies (never paste upload command output verbatim into `log.txt`)

**Gate G7:** ZIP listings inspected member-by-member; clean-room hash-identical rerun; secrets scan (`secrets-exposure-review`) clean over repo + staged transcript; participant reviews file list + SHA-256 hashes + sizes before any upload.

## Phase 8 — Upload → finalize → interview `[S gate → done]` · Lane A main, E/F support

- [ ] Live requirements re-read via MCP (`get_orchestrate_submission`); state each slot's limit + formats
- [ ] Per slot: fresh single-use upload URL → run returned command **once** (never log/share the URL) → `code-zip` then complete step `code`; `output-csv` then complete step `output-csv`; `chat-transcript` then validate. Failure/drop → new URL, retry once
- [ ] Replacements allowed pre-final with fresh URLs; revalidate after any change; changed files invalidate any pending final review
- [ ] Browser fallback written alongside MCP path (same exact-file review discipline; if MCP fails late, browser upload must be executable without inventing steps)
- [ ] Final review: `validate` → exact-file review (account/files/SHA-256 hashes/warnings) → explain the lock → **wait for a new explicit participant yes** → finalize with handle + `confirmed:true` → read status back. Target: finalized by 11:00 UTC
- [ ] AI interview: start immediately after finalizing, well before 13:30 UTC close; debrief notes from Lane C/E

**Gate (done):** submission status read back as completed + interview completed/links captured. File upload alone is NOT completion.

---

## Parallel work map (multiple agents where safe)

Main agent integrates all lanes and owns gates. Sub-agents get **disjoint files only** — never two writers on one file — and identify themselves in `log.txt` entries (parent agent per AGENTS.md). Parallelism never skips a gate.

| Lane | Work | Files owned | Can run parallel with |
|---|---|---|---|
| A — Data/tools/planner (main agent) | Phases 1–3 core, 6 run, 8 upload | `code/main.py`, planner modules | B, C, E, F |
| B — Checker/tests | Phase 4 (from Phase 1), fixture teeth tests | `code/checker.py`, `code/tests/` (inside zip) | A, C, E, F |
| C — Evaluator | Phase 5, failure analysis (from Phase 1 skeleton) | `code/evaluation/` (single owner incl. `main.py`) | A, B, E, F |
| D — Creative extraction (deterministic) | Phase 3 tag/copy/segment extraction + single seam stub (off, never called); merged into Lane A until G1 passes | `code/creative*`, seam stub module | A (tools), B, C |
| E — Docs/packaging | `code/README.md` skeleton from Phase 0R (updated per phase), Phase 7 staging/listing checks deferred until G6 | `code/README.md`, `code/package.py`, `submission-stage/` (Phase 7 only) | A–D, F |
| F — Interview prep | Constants sheet from G2, defense notes + timed mock by 09:30 UTC | `interview_defense.md` (repo root) | A–E |

Log discipline under parallelism: main agent is the **sole `log.txt` writer**; sub-agents return findings to the main agent for logging (identified by lane), never append concurrently.

Sequential spine (never parallel-skipped): G0 → tools → samples pass → checker teeth → full run → packaging → upload → exact review → finalize → interview.

## What NOT to do

- Do not edit anything under `dataset/`; do not hand-edit/patch `output.csv` rows (fix solution → rerun)
- Do not use evidence after `as_of`, ineligible scopes/ads, or over-limit secondary metrics; do not invent records, citations, creative details, timestamps, or history
- Do not credit an isolated creative element from a confounded comparison; do not subtract test costs from `unallocated_budget_usd`; do not benchmark peers unless comparable
- Do not put dataset, venvs, caches, `.git`, secrets/`.env`, or nested zips in `code.zip`; never log/share single-use upload URLs
- Do not clone a second copy, re-add an upstream remote, or push anywhere except our own repo
- Do not fabricate `log.txt` entries/traces, backfill timestamps, or create placeholder outputs/ZIPs to satisfy files
- Do not start a phase whose gate is red; do not prepare/upload without the participant's explicit request; do not finalize without exact review + a new explicit yes

## What the participant has learned so far (check when understood)

- [x] Real issue: per-case budget allocation under primary metric + secondary limit, evidence cutoff `as_of`
- [x] Delivery dimensions (where) vs creative tags (what) vs performance metrics (what happened)
- [x] A/B isolation rule; completed vs proposed tests; peer comparability
- [x] Output contract shape (8 columns, JSON arrays, `null` vs `0`) at awareness level — detail in Phase 0
- [x] Evaluator = Evidence / Reasoning / Decision per case; samples first, then 500
- [x] Submission = 3 files (code.zip / output.csv / chat_transcript.zip), 52,428,800 bytes each; finalize locks files; interview required after
- [x] Scoring signals (30/30/30/10, may vary); no official top-0.1% cutoff published; past-edition sub-rubrics/tie-break as priors (see `evaluation_rules.md` annex)
- [x] Own-repo setup, `.agents` skills, transcript discipline, MCP **deterministic-first** runtime decision (no API key)
- [x] Proven by research: cutoff = latest `reported_on <= as_of`; budget identity; cap formula; funding gate (all 59 funded samples confirmed + meets_limit)
- [ ] Still to freeze in Phase 0R: exact JSON field shapes per column (transcription task), tie-break, `fits_deadline`, signed-slot subtype, language rule
- [ ] Still to learn in Phase 3: how creative evidence (tags/media/video segments) maps to specific sample cases

## Risks / unknowns register

| Risk | Impact | Mitigation / gate |
|---|---|---|
| LLM provider/key/model/budget unconfirmed | Hybrid lane blocks; token report wrong | **Resolved:** no API key → deterministic-only shipped agent, LLM seam stub off; explicit zero-model usage report (Phase 0R) |
| Cutoff semantics (`reported_on` vs `settles_on`) misread | Future-data leakage, invalid decisions | Proven rule (latest `reported_on <= as_of`, 270/270 samples); freeze per-source table at G0R, shared by planner/checker/evaluator |
| Secondary-metric forecasting for pending outcomes | Wrong limit verdicts | Empirical gate: fund only confirmed + meets_limit (59/59 samples); pending = `null`, never invented |
| Full-run time blowout / crash mid-run (500 cases) | Miss deadline, lost work | Deterministic resumable runner: per-case isolation, atomic writes, progress logging, resume skipping identical-hash cases; G2 runtime extrapolation |
| Parallel agents edit-conflict | Corrupted code | Disjoint file ownership (map above); main agent integrates + verifies |
| Packaging includes dataset/secrets | Invalid/leaky `code.zip` | Phase 7 exclusion list + clean-room rerun + secrets scan |
| Orchestrator built blind (no key to test/calibrate) | Dead machinery, interview liability, deadline compression | Thin single seam shipped today; multi-model machinery deferred behind baseline-table activation thresholds (uc1) |
| Spec-freeze overrun past G0R timebox | Zero-artifact deadline miss | ≤60-min box, defaults freeze on expiry (field contract excepted), thin slice first after G0R |
| Flat-script agent-ness cap | Code/Interview margin loss vs tool-using competitors | Observable routing traces in Phase 1 (uc4); evaluator checks trace↔evidence agreement |
| Generic rationale hits justification cap | Output rows capped even when allocation right | Every rationale carries numeric fact slots (primary value, secondary status/limit, unallocated, cited detail); evaluator fails slot-free boilerplate (flaw-injection fixture) |

## Every-conversation protocol (standing rule — also in AGENTS.md)

1. **Start:** read this file's Current snapshot + last gate; state in one line where we are and the proposed next step.
2. **Confirm before:** ★ Phase-0R decisions, any LLM spend, packaging, uploading, finalizing, deleting, pushing public changes, or waiving a red gate. Under the dated 2026-12-13 exception recorded in AGENTS.md, routine phase gates advance on executed evidence and are reported in the log; do not ask again for routine gates.
3. **During:** load the mapped `.agents` skills; sub-agents stay in their lane/files and log as themselves.
4. **End:** run the phase's checks and show real output; update checkboxes here; append the `log.txt` entry. Routine gates may advance on executed evidence under today's exception; pause for the participant-held confirmations in step 2.

---

## Autoplan review record

### CEO re-review (2026-12-13, updated plan) — accepted obligations

<!-- autoplan-accepted:ceo -->
- Scored-set census in Phase 0R/G1 before Phase 3 coding: template/subtype/test/peer/video/language/new-creative feature counts + projected abstain rate; scope Phase 3 from census numbers, not assumptions. Verification: census table in log/output at G1.
- Text-field agreement added to G2/G5: required fact slots present, cited creative detail present, comparison changed/fixed fields present, exact substring/ID support; unsupported prose stays INDETERMINATE with scored-set count reported. Verification: agreement report incl. text fields at G2, slice counts at G5.
- Time-triggered drop order: if behind timeline, defer first checker-code mutants and nonessential aggregates, then freeze features; if timed mock fails, remaining work limits to code/README/log alignment + packaging. Verification: drop order executed/recorded in log if triggered.
- Governance reconciliation: Every-conversation protocol steps amended so the dated deadline exception overrides routine confirmations today, while ★ decisions, packaging/upload, finalize, and red-gate waivers remain participant-confirmed.
- UC-CEO-1 (from CEO R1): **RESOLVED** by participant decisions recorded at lines 16 and 19. The ≤60-minute timebox applies; recorded one-line defaults freeze at expiry, but the field-level contract must be complete before Phase 2 serialization. Completing the contract table remains open work, not an unresolved policy choice.
- UC-CEO-2 (from CEO R2): **RESOLVED** by participant decisions recorded at lines 19 and 103. A checkpoint-grade bundle is sample-mode G4 plus clean-room subprocess proof of main/checker/evaluator; prove it early in the build. This does not authorize upload, which waits for a G6 candidate.
- Taste (provisional): deferred LLM machinery labelled "post-lock roadmap — not built and not tested" (d1); routing traces emitted by planner/tool branches themselves with branch counts + Phase 5 trace-agreement check (d2/uc4 scope retained); sample-extrapolated defaults labelled hypotheses with scored-set diagnostic hand-traces for rare objective/operator/pending combinations (d3).
<!-- /autoplan-accepted:ceo -->

### DX re-review (2026-12-13, updated plan) — accepted obligations

<!-- autoplan-accepted:dx -->
- One packaging route end-to-end: SUBMISSION.md gains a superseded banner pointing to `py code/package.py` as the only recipe (requirements unchanged); README/todo already say so — remove the contradiction at SUBMISSION.md:17-28.
- Governance text reconciled: Every-conversation protocol steps themselves (AGENTS.md + todo.md) amended to state the dated deadline exception overrides routine confirmations today; ★/package/upload/finalize/red-gate confirmations remain participant-held.
- Traces/manifest locations frozen: run writes `manifest.json` + `traces.jsonl` at repo root (evaluator defaults `--manifest manifest.json --traces traces.jsonl`); packager copies traces into zip at `evaluation/traces.jsonl`. One location, stated in todo Phase 0R + code/README.
- Sampled verify sequence published alongside full verify (checker/evaluator `--samples` forms) in todo Phase 4 + code/README.
- Phase 4 retitled to checker + stdlib tests: shipped tests run via stdlib `unittest` (exact invocation frozen in Phase 0R, e.g. `py -m unittest discover -s code/tests`); pytest dev-only, never on judge/clean-room path.
- Per-tool defaults table frozen in Phase 0R (main/checker defaults = decided paths; evaluator defaults incl. --manifest/--traces) and mirrored in code/README.
- Transcript packaging PowerShell block frozen: `py -m zipfile -c/-l/-t` forms plus OpenCode export with UTF-8-safe redirection (`| Out-File -Encoding utf8` or native flag), replacing bash-only forms in participant-facing docs.
- Flag wording corrected: shared `--data-dir`/`--out` on all three tools; evaluator additionally `--manifest`/`--traces` (not "identical flags").
- Taste (provisional, d4): `--llm off` flag + refuses-on behavior documented in code/README and Phase 1 `--help` scope at skeleton time.
- UC-DX-1/UC-DX-2 (= CEO UC-CEO-1/2): **RESOLVED** by participant decisions at lines 16, 19, and 103; see the CEO rows above. Finishing the field contract and proving the checkpoint bundle remain open implementation obligations.
<!-- /autoplan-accepted:dx -->

### Eng re-review (2026-12-13, updated plan) — accepted obligations

<!-- autoplan-accepted:eng -->
- Allocation order frozen per objective (fixing recorded tie-break direction): cost ranks ascending, max/net descending with exact ranked quantity per objective stated; greedy fill decrements scope-aggregate + ad-limit caps to effective cap, remainder-to-unallocated in integer cents; G2 replays all 37 sample amounts at 0-cent tolerance.
- Metric aggregation/input table frozen at G0R: delivery pooling (spend/outcomes summed per scope+ad), secondary pooled numerator/denominator, status derivation, max projection rate, net input priority (request outcome_value -> question signed terms -> ad_limits reason prose) with empty-incentive semantics, remaining_capacity projection caps; scored-census counts of missing inputs recorded.
- Shared-core seam frozen: `code/core.py` pure cutoff + Decimal metric/cap functions (no I/O); per-tool loaders keep separate SQL; `evaluation/main.py` bootstrap via `Path(__file__)` parent insertion; subprocess tests invoke all three documented commands (repo root G1, clean-room root G7).
- Artifact path/mode table frozen: one owner tool x repo path x zip path x samples-mode path for manifest/traces/evaluation.md/usage_report.md (samples smoke must not clobber full-run artifacts; paths derived from --out/--samples); evaluator named writer of both reports from manifest.
- Exception semantics frozen: startup validation (files, brief index all referenced campaigns, key uniqueness) exits 1 with no output; per-case planner exception emits contract-valid abstain row (empty allocations, full budget unallocated, reason-coded rationale), summary `errors=N`, exit 1; evaluator maps to FAIL `D-PLANNER-ERROR`; poisoned-case fixture tested.
- JSON emission + text rules frozen: Decimal->JSON per-field emission (money cents->int/2dp normalized; rates ROUND_HALF_UP at stated dp matching samples), checker parse_float=Decimal exact-after-rounding compare; narrative text collapses whitespace/control and strips leading formula chars, citation substrings stay byte-exact.
- Cutoff table completed: eligible iff eligible=1 (NULL/0 ineligible); measurement_definition recorded-not-filtered only after scored census counts placeholder/provisional selected rows; pending selectable iff reported_on<=as_of with future settles_on; secondary selection key + window rule; boundary fixtures (==as_of, reported<settles, settles<reported<=as_of).
- Performance mechanism frozen: load-once index key list (case->scopes, scope->deliveries, delivery->sorted snapshots, (scope,ad)->sorted limits, ad_id, campaign_id, comparison/delivery), dataset-hash file list = read inputs only (8 sqlite + request CSVs + briefs, media never opened/hashed), per-tool budgets with logged actuals, G2 extrapolation = median per-case time excl. load x500 + load time recorded in log.
- fits_deadline trigger frozen from scored census (enumerated result-deadline phrasings only; CSV decision_deadline column is NOT the trigger), estimator formula + insufficient-data emit rule recorded; samples contain zero fits_deadline rows so validation is by hand-traced scored diagnostics.
- A/B census + grammar frozen before Phase 3 coding: all 98 comparisons' prose template families (126 changed / 118 held_fixed distinct values measured), shared-list sentence parsing, drop arm-location sentences, multi-change => multiple varied + no isolated credit; language keyword/script set frozen in config.py with bounded trigger only.
- Security gates strengthened: pre-push secrets/signed-URL-pattern scan at every push (not only G7); G7 unzip staged transcript and grep-zero proof recorded; injection fixture (SQL-ish and instruction text in copy/question) must not change allocation; media paths resolved under data-dir with traversal rejection if ever opened.
- Packager allowlist frozen as tracked-source + named-generated paths hash-checked against manifest; clean check excludes named generated paths; script `code/package.py` asserts exclusions/sizes, tested on dirty-generated fixture.
- Exit/progress table frozen per tool (main 0/1/2 incl. errors=N; checker 0/1/2; evaluator 0 completed incl. FAIL verdicts/1/2); progress to stderr; atomic temp file in --out directory; locked-output fixture tested.
- Test mapping adopted in Phase 4 text (flow -> test -> where, replacing the absent T1-T26 claim): CLI subprocess, brief index, core cutoff, metrics per objective, allocation caps, creative substring, A/B + language, proposed-test cost/time, serializer bytes, checker teeth, gate separation, evaluator both-directions, seam-off CLI, error paths, artifact non-clobber, packaging/clean-room, transcript/secrets scan, usage reconciliation.
- Taste (provisional, d5): run_id deterministic (truncated SHA-256 of canonical config + dataset hashes + argv), UTC timestamp informational only and excluded from run_id and hash comparisons; manifest itself never hashed by checker/evaluator.
- UC-ENG-1 (from ENG-14): **RESOLVED** by participant decision at line 19. The invented-ID seam fixture is deferred post-lock; checker-code mutants are development-only and non-gating; resume/cache requires its recorded measurement trigger. These are settled scope decisions.
- UC-ENG-2 (= CEO UC-CEO-1/2): **RESOLVED as policy** by participant decisions at lines 16, 19, and 103. The field-level contract must be complete before Phase 2 serialization; the checkpoint bundle is sample-mode G4 plus clean-room subprocess proof of all three tools. Completion and proof remain required work, not pending decisions.
<!-- /autoplan-accepted:eng -->
## Review record
