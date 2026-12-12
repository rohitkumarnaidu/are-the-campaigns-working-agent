# Evaluation Rules — Are the Campaigns Working? (December 2026)

The working rules for checking, evaluating, and judging every agent run in
this repository. Distilled from `problem_statement.md`, `SUBMISSION.md`, and
the HackerRank Orchestrate Knowledge Base scoring page. If anything here
conflicts with the problem statement, submission guide, or live MCP
requirements, those win.

**Read this file before writing the contract checker, before writing or
running the evaluator, and before claiming any run is complete.** Phase gates
and test steps live in `todo.md`; this file defines *what correct means*.

## Target: top 0.1% — no weak signal

Our ambition is **top 0.1% rank — the top 1 out of every 1000 participants,
aiming for #1**. Hackerrank does not publish an official cutoff score or
participant count for that band, and weights can vary by edition, so this is
our quality bar, not a guaranteed threshold: **every scoring signal must be
strong. One weak signal caps the rank.**

| Signal | Weight* | What it rewards | Typical failure |
| --- | --- | --- | --- |
| Output file (`output.csv`) | 30% | Evidence-correct allocations for all 500 cases: eligibility, budget, primary metric, secondary limit, `as_of` discipline, real citations, sound comparisons/tests | Contract-invalid rows; clicks-chasing; future-data leakage; invented claims |
| Code ZIP (`code.zip`) | 30% | Runnable, deterministic, defensible agent + evaluator; one documented command reproduces `output.csv`; clean README; no secrets/dataset inside | Cannot rerun; overcomplex or unexplained architecture; secrets or provided data in the ZIP |
| AI interview | 30% | Defending every architectural, evidence, and trade-off choice — including honest limitations | Cannot explain own agent; bluffing limitations |
| Chat transcript | 10% | Genuine ownership: precise instructions, iteration, verification, safety awareness in `log.txt` + traces | Fabricated/backfilled history; no verification visible |

\* Weights per the Knowledge Base for this edition; may vary by edition.

Top-tier therefore means all four checklists in "The top-tier bar" below pass
together — a perfect CSV with an indefensible interview, or beautiful code
that cannot reproduce its CSV, is not top 0.1%.

**Prior-edition published detail (hypothesis for December, not confirmed):**
May 2026 published sub-weights — Code: architecture 30 / prompt-tool craft 30 /
robustness 25 / rigor 15; Interview: depth-ownership 40 / problem-judgment 25 /
communication 20 / honesty 15; Chat: ownership 35 / specificity 25 /
iteration-verification 25 / safety 15 — plus tie-break Interview > Code >
Output > Chat, and an output-justification cap (~70 for a right action with
empty/generic/contradicting justification). Sources: HackerRank May blog
("Behind the Scenes of HackerRank Orchestrate",
https://www.hackerrank.com/blog/behind-the-scenes-of-hackerrank-orchestrate)
and the official May criteria repo
(https://github.com/interviewstreet/hackerrank-orchestrate-may26/blob/main/evalutation_criteria.md),
via the deep-research report in `research/2026-12-13_campaigns-agent/` (accessed 2026-12-12).
Past-edition analyses also found the four signals weakly correlated (no pair
Spearman >0.45 in May; every Top-10 was top-quartile on all four), which is
the evidence behind "no weak signal". Treat all of this as a prior until
December instructions say otherwise.

## How the agent works, end-to-end (per case)

1. Read the request: `case_id`, `campaign_id`, `question`, `as_of`, deadline, budget, objective, success event, secondary metric/limit.
2. Load the campaign brief for that `campaign_id` (goal, audience, qualifying outcome, budget, deadline).
3. Restrict to **eligible scopes only** for that `case_id` (`case_scopes`), with per-scope/ad limits (`ad_limits`).
4. Pull delivery evidence for those scopes, join by `ad_id` to the catalog, match each delivery to its own outcome/secondary reports.
5. Use **only evidence available by `as_of`** (publication/reporting dates and measurement definitions respected — see Evidence rules).
6. Follow the funnel impressions → clicks/interactions → starts → **confirmed qualifying outcome**, plus the secondary metric with its counts and review window.
7. Inspect the actual creative (copy, image, video) **only where a creative detail could change funding or a test recommendation**.
8. Compare fairly (Comparison rules), judge against the primary metric and secondary limit, then allocate budget to ad+scope placements.
9. Leave unsupported spending **unallocated** and explain what evidence would change the plan.
10. Emit one output row (Output contract) → contract checker validates → evaluator verdicts the case.

## Evidence rules

- **Correct scope, correct records.** Brief by `campaign_id`; scopes by `case_id`; deliveries by `scope_id`; ads by `ad_id` (`ad_source` separates campaign ads from peer ads); reports by `delivery_id`. A claim traced to another case's scope is a failing verdict, however good it sounds.
- **Cutoff discipline (`as_of`).** Base today's allocation only on evidence available by `as_of`. Respect each report's publication/`reported_on` semantics and `measurement_definition`; a snapshot published after the cutoff, or settled after it, is not evidence for that decision. Latest-market results still coming in are *pending*, never assumed.
- **Pending ≠ zero.** Use `null` for pending/undefined counts and numeric `0` only for confirmed zeros — in calculations and in JSON cells.
- **Citations must be real.** Every metric, creative, and comparison claim traces to a source ID in `evidence_refs_json` stating what it supports. No invented IDs, numbers, timestamps, or copy lines.
- **Peer evidence is conditional.** Peer/competitor performance is a benchmark only when goal, audience, and measurement window are comparable; otherwise it is idea-source only and must be labelled as such.

## Comparison rules (plain words)

- **Where to invest = delivery dimensions:** country, region, language, age band, platform, placement, date, device (iOS/Android/web).
- **What to keep or test = creative tags:** person/object/background in image, video opening scene/story/audio, headline/offer/call to action in copy.
- "Order now" is **creative**; how many people clicked it is a **metric**. Judge both kinds of comparison against the primary metric and the secondary limit.
- **A/B test, isolated change:** when audience, placement, and offer are held fixed, credit the specific changed element. When variants differ in several ways, compare the **full ads** and say so — no element-level credit.
- **Language comparison:** check both the ad copy's language and the audience's language setting.
- **Completed test:** use **both arms** — what changed, how primary and secondary metrics moved, and whether the result changes today's recommendation.
- **Proposed test** (when more evidence would change the decision): state the arms, what changes, what stays fixed, and which result on the primary and secondary metrics would change the plan. Today's allocation still rests on evidence by `as_of`; the test is a later plan for the client.
  - If the request gives test prices: add **both arms' cost + any one-time fees**, compare to budget left **after** the recommended rollout. That estimate lives in the proposed comparison; `unallocated_budget_usd` is calculated from rollout allocations alone.
  - If the request gives a date for using the result: include time for **both delivery and reporting**.
- **Creative ↔ placement:** justify spending from campaign records and the creative viewers actually saw. If a creative detail changes the decision, cite the **exact timestamp, image detail, or line of copy**. Video windows are measured from the start of the linked original video and must include the window bounds when the portion played matters.
- **Segment engagement** helps choose what to test (e.g. demo shown late → test a cut opening with the demo); **qualifying outcomes** decide whether to fund the change.
- **New creative requested:** give a usable brief (image/video scene, headline/copy, CTA as applicable) citing the creative details and campaign results that led to it.

Illustrative trap: the most-clicked ad can be the worst plan if its fulfilled-order cost is high or its return rate breaks the secondary limit. Clicks are a funnel step, not the client's qualifying outcome.

## Output contract rules

`output.csv` at the repository root, **generated by running the solution — never hand-edited, patched, or post-processed**. If a check fails, fix the solution or its writer and rerun.

- Exact header, in order: `case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale`
- Exactly one record per scored request (500), every `case_id` matched exactly once against `marketing_requests.csv`
- Each `_json` cell is an **array of objects** (`[]` when no entries); populated cells use **compact, single-line JSON**; file is UTF-8 with LF line endings
- `allocations_json`: ad ID + scope ID + USD amount per funded placement; `unallocated_budget_usd`: budget left after allocations (test costs excluded — see Comparison rules)
- `decision_metrics_json`: primary and secondary metrics supporting the plan, their status, and the secondary-limit check (include forecasts/uncertainty/test-feasibility fields when the request calls for them)
- `creative_recommendations_json`: keep/edit/make, with the creative element and its evidence
- `comparisons_json`: completed findings or proposed A/B designs (arms, changed, fixed)
- `evidence_refs_json`: source IDs with a note on what each supports
- `rationale`: brief fit to goal, budget, and secondary limit

## Contract checker rules (deterministic gate — before any semantic judging)

A mechanical checker (Phase 4 in `todo.md`) must pass before the evaluator's
judgment means anything:

1. Header exact; parsed record count and `case_id` coverage exact (no dupes/missing/extras)
2. Every `_json` cell parses as an array of objects with the field-guide shapes; compact single-line; `null` vs `0` respected
3. Every allocated `(ad_id, scope_id)` exists, belongs to the case, and is eligible; per-ad/scope limits respected by date
4. Budget reconciliation: allocations + `unallocated_budget_usd` reconcile to the request budget **exactly in integer cents (tolerance 0)** after the frozen rounding rule; amounts are finite numbers ≥ 0 (allocations > 0)
5. Secondary-limit status present and computed from the cited records; evidence-ref IDs all exist, belong to this case's chain, and are by-cutoff
6. Seam (frozen): checker and evaluator **share** pure cutoff + Decimal metric/cap functions (single source of truth, unit-tested) but use **separate SQL retrieval and ID-index paths** — independence lives in recomputation and retrieval, not duplicated plumbing. Field shapes follow the frozen allowlist (field guide ∪ worked-sample fields, extra-field policy per Phase 0R table)

The checker must also have **teeth**: deliberately broken fixture rows (bad header, duplicate case, over-budget, ineligible scope, broken JSON) must fail. A checker that never fails proves nothing.

## Evaluator rules

Write and run the evaluator on the whole agent (Phase 5 in `todo.md`). Develop
the checks first on the 37 samples + worked plans in `sample_output.csv`, then
run all 500 scored cases. One verdict per scored `case_id` in
`evaluation/evaluation.md` (inside `code.zip`), each with its reason and
relevant steps. Review every case on three axes:

- **Evidence** — Did the agent retrieve the relevant brief and records from the correct scope, using only evidence available by the cutoff?
- **Reasoning** — Are metrics calculated from the right records? Do creative claims follow from the evidence? Where a test is proposed, does the design answer the client's question and address cost and timing when specified?
- **Decision** — Does the final plan follow the client's objective and respect eligibility, budget, and the secondary metric limit?

**Verdict taxonomy (frozen):** per axis `PASS | FAIL | INDETERMINATE`
(`INDETERMINATE` = pending/unavailable evidence, mirroring `meets_limit=null`),
Decision axis also `SUBOPTIMAL` (contract-valid but dominated allocation).
Case overall precedence: contract-fail > FAIL > INDETERMINATE > SUBOPTIMAL >
PASS. Mandatory reason codes include `E-WRONG-SCOPE`, `E-FUTURE-EVIDENCE`,
`E-INVENTED-ID`, `E-WRONG-CASE-ID`, `R-METRIC-MATH`, `R-PENDING-AS-ZERO`,
`R-CONFOUNDED-CREDIT`, `R-PEER-INCOMPARABLE`, `R-TEST-COST`, `R-TEST-TIME`,
`R-CREATIVE-UNGROUNDED`, `R-UNSUPPORTED-CLAIM`, `D-BUDGET`, `D-INELIGIBLE`,
`D-AD-LIMIT`, `D-SECONDARY-BREACH`, `D-UNSUPPORTED-SPEND`, `D-DOMINATED`,
`D-TEST-COST-LEAK`. Evaluator mechanically checks enumerated numeric/ID/
substring claims; subjective remainder stays `INDETERMINATE` + participant
spot-audit — rationale text is decomposed only into those enumerated claims,
never free-text impressionistic judging.

Rules: verdicts must be earned per case (no rubber-stamp pass-all); failures
are categorized and counted; fixes go into the agent/checker and the run is
repeated — output rows are never patched to pass. Spot-check that known-flawed
fixture plans receive failing verdicts.

### Usage report rules

`evaluation/usage_report.md` (inside `code.zip`) from the **exact final run**
that produced the submitted `output.csv`: model providers and names, number of
model calls, input and output token counts, total tokens and average per
request, estimated total cost and cost per request (per-model breakdown +
overall totals if multiple models). Keep API keys, credentials, and sensitive
configuration out of all submission files. A zero-call run states "zero model
calls in this run" explicitly with the manifest run_id/output hash — it must
never imply capability that was not exercised.

## LLM/Gemini boundary (production rule)

Decided 2026-12-13 (see deep-research report Finding 3): **deterministic code
decides; an LLM — Gemini or any other — never allocates.** If an API key
becomes available, an LLM may be enabled only as an off-by-default advisory
adapter behind strict conditions. **Multi-model orchestrator machinery
(routing, cache, ledger, pricing, calibration harness) is deferred
post-lock scope:** activation requires a zero-LLM baseline table (task ×
deterministic baseline × gold source × metric × threshold) with executed
shadow numbers passing per task — verdict `UNKNOWN = off` for every row
today. The shipped seam is one protocol stub, flag off, zero calls asserted
in traces.

- Bounded tasks only: novel-phrasing subtype classification (strict enum
  schema), creative semantic tags, rationale paraphrase confined to computed
  fact slots, proposed-test wording drafts.
- Every LLM output is schema-validated **and** business-validated in code:
  IDs/numbers must belong to the retrieved fact set, eligibility/cutoff/caps
  rechecked deterministically; any mismatch falls back to the deterministic
  output and is trace-flagged.
- Activation preconditions (post-lock roadmap — not built or tested today):
  content-hash caching (case + evidence snapshot + prompt/schema/model),
  per-call token/cost ledger deduped by response ID with pricing snapshot,
  shadow-mode calibration on the 37 samples showing measurable gain over
  the deterministic baseline before activation on any scored path. The
  shipped seam is one stub function, flag `--llm off` (refuses-on), zero
  calls asserted in traces.
- Judge-style use stays offline advisory (swap-order consistency, binary
  rubric, κ calibration vs. gold labels) and can never override the contract
  checker, flip a verdict to PASS, or change an allocation.
- With no API key (current state), the shipped run makes **zero** model
  calls and the usage report says so explicitly — no fabricated numbers.

## The top-tier bar (all four signals, together)

- **Output:** contract-perfect (exact header, 500/500 cases, valid JSON) *and* decisions evidence-correct — right scope, right cutoff, right metric math, secondary limit respected, citations real, test cost/time logic exact.
- **Code:** one documented command reproduces `output.csv` deterministically; clean, defensible architecture with **observable tool-routing traces** (per case: trigger features → tools called → planner branch) distinguishing an agent from a flat script; solution README with setup/run instructions; no secrets and no provided dataset inside `code.zip`; fresh archive inspected and clean-room rerun verified before submit.
- **Interview:** you can defend every choice and honestly name limitations — this is where shallow or copy-paste work dies.
- **Transcript:** genuine `log.txt` + traces showing precise instructions, iteration, verification, and safety awareness — maintained every turn from day one, never fabricated or backfilled.

A run is complete only when the contract checker is green, the evaluator has
verdicts for all 500 cases, and the usage report reconciles to that exact
run (see gates in `todo.md`). Packaging, upload, and finalization rules in
`SUBMISSION.md` still require the participant's explicit preparation request,
exact-file review, and a separate final confirmation.
