# Lane C — What Existing Apps, Libraries, and Prior Winners Already Solved

*Extends `research/2026-12-13_campaigns-agent/report.md`; does not re-derive its dataset
forensics (the `as_of` cutoff rule, the three-way cap, the funding gate). This lane asks a
different question: given those mechanics, which ideas from the commercial
marketing-budget world, the open-source optimisation/eval ecosystem, and previous
Orchestrate winners are worth importing into a stdlib-only, no-API-key, deterministic
500-row batch agent — and which are actively wrong for it.*

**Method.** Parallel web retrieval against primary documentation wherever it existed
(Google Ads Help, Meta Business Help, vendor docs, library docs, winner writeups, the
HackerRank blog). Vendor marketing pages are labelled as vendor claims. Where a page
would not load, the claim is marked *medium* confidence and says so. Full evidence in
Lane-specific source/evidence exports are unavailable in this checkout; see
the report's methodology and open claim-support gate. Do not treat this lane
as a citation-complete evidence ledger.

**Feasibility vocabulary used throughout.**

| Tier | Meaning |
| --- | --- |
| **today** | Pure Python standard library, fits the current pipeline, ships before lock |
| **post-lock** | Needs a third-party dependency, a solver binary, an API key, or dense per-client history we do not have |
| **no** | Structurally incompatible with a one-shot offline batch of independent requests |

---

## 1. The commercial landscape is three different products wearing one name

"Budget optimisation" in the market means three unrelated things. Separating them is the
single most useful move in this lane, because two of the three have nothing to teach us
and one has almost everything.

### 1.1 Platform-native planners: forecast inside one auction system

**Google Ads Performance Planner** simulates the ad auction rather than modelling the
business. Its own help page describes it as simulating "relevant ad auctions over the last
7 to 10 days", then forecasting outcomes at different spend levels, including seasonality,
competitor activity, landing page, and conversion delay. Eligibility is gated on data
sufficiency: at least 3 clicks, 10 impressions, 1 conversion, and no bid-strategy change
in the last 7 days.

Two details matter more than the forecasting machinery:

1. **It recommends zero.** The planner "may propose a budget of $0 USD for some campaigns"
   because they "aren't contributing to the most efficient spend distribution, and it may
   advise pausing them."
2. **It refuses to forecast on thin evidence.** Thresholds are explicit numbers, not a vibe.

That combination — *explicit evidence floor, and a first-class "fund nothing here" answer* —
is directionally consistent with the task's requirement to leave unsupported rollout
spending unallocated. The published output contract does **not** define
`estimated_cost_usd` or `fits_budget` fields. Where the request supplies proposed-test
prices, those estimates belong in the proposed comparison; they are not rollout allocations
and do not reduce the unallocated rollout remainder. Performance Planner is a product
analogy, not a source of December output fields.

**Meta Advantage+ campaign budget** is the opposite philosophy: "you set one central
campaign budget" and it "continuously distributes in real time to ad sets with the best
opportunities, throughout the course of your campaign." It is a closed-loop controller
with a feedback signal. We have no loop and no signal after the fact. The adoptable part is
only the *shape* of the decision — one central pool, per-node caps, redistribute to the
best opportunities — which we already implement as budget-minus-caps. The real-time part is
rejected outright (Section 7).

> **Vendor-claim note.** The Meta quotes describe intended behaviour, not measured lift. The
> help page would not load here; that quote comes from the indexed snippet and is marked
> *medium* confidence in the original lane notes; the lane-specific evidence
> export is unavailable here, so this confidence label has not been
> independently audited against a saved evidence record.

### 1.2 Measurement vendors: the part that is genuinely instructive

This is where the vocabulary we lack comes from. Four vendors, four consistent ideas.

**Nielsen** defines the category: "the use of statistical analysis to estimate the past
impact and predict the future impact of various marketing tactics on sales." Our agent does
neither; it reads reported outcomes and applies rules. Naming that gap is an interview asset.

**Northbeam** states the mechanism plainly: MMM "uses time-series data to build a
regression model that predicts marketing outputs (sales, revenue) from marketing inputs
(spend by channel, over time)." Time series. That single phrase is the reason we cannot
adopt it (Section 7), and it is also the reason we should not pretend to.

**Prescient** is the most useful source in the entire commercial set, because its public
documentation is unusually candid about *how to use* a model's output:

- "The answer cannot be calculated by multiplying the historical ROAS by the new spend
  amount. Media performance is nonlinear."
- "A campaign with extremely high ROAS may be underfunded."
- "The plan with the highest ROAS is not necessarily the plan that creates the most total
  value."
- Eligibility floors: "at least seven nonzero-spend days during the previous 365 days and an
  average of at least $50 per nonzero-spend day."
- "Forecasts are estimates, not guarantees."
- "AI does not replace the underlying MMM or independently invent media-performance
  forecasts."
- Recommendations "should be treated as decision support—not as an automatic instruction."

Those seven lines are a design review of our own agent. We already refuse to extrapolate
ROAS (we spend stated costs against stated budgets). We already gate on evidence. What we
do **not** yet do is say so out loud — per case, in the trace, in the reasoning text. That
is cheap and it is the highest-leverage import in this lane.

**Measured** closes the loop with experiments: "Causal MMM calibrated with incrementality
tests", part of a "triangulated measurement system". The idea — calibrate a model against
ground truth you paid for — is right, and unusable here because we cannot run a test. We
can, however, borrow the *reported-versus-incremental* distinction when writing
limitations.

**Recast** publishes a Bayesian MMM calibrated with lift tests; its pages were not quotable
at this lane's precision, so that idea is evidenced from Meridian instead (Section 3.1):
"Seamlessly convert and adjust your experiment results as priors for Meridian."

### 1.3 Budget-workflow software: the accounting discipline

**Planful for Marketing** is the useful reference here because its help centre is public
and specific. Admins "allocate the budget on a monthly, or quarterly basis to segments";
after edits, "the **Total Budget vs. Allocated** calculation will display any remaining
amount not yet allocated to a segment"; and a budget can be saved "as the reference point
for comparing with previous budgets" (Baseline), alongside Draft/Test/Read-Only/Live
states.

Three transfers, all free:

1. **Remainder is a named number, not a rounding error.** Our contract's "leave unsupported
   spending unallocated" is the same accounting identity. Make it visible per case.
2. **Baseline vs proposal.** Every recommendation should be comparable to a naive baseline
   (fund by raw metric, no caps) so the delta is a number, not a claim.
3. **State labels.** A run is `draft` until the checker passes; the submitted artifact is
   `final`. One field, real audit value.

**Allocadia** and **BrandMaker** were searched; no primary documentation yielded a quotable
claim, so nothing here rests on them. Their positioning — central plan, actuals vs plan,
reallocation — adds no mechanism beyond Planful's.

### Table 1 — What each commercial product computes, and what actually transfers

| Product | Core computation | Inputs it needs | What transfers to us | Verdict |
| --- | --- | --- | --- | --- |
| Google Ads Performance Planner | Simulated auction → forecast at spend levels | 7–10 days of auction data, conversions | Evidence floors; "$0 / pause" as a real answer; conversion-delay awareness | **Adopt vocabulary** |
| Meta Advantage+ campaign budget | Real-time redistribution across ad sets | Live delivery signal | One pool + per-node caps (already have); continuous reallocation | **Adopt shape, reject loop** |
| Nielsen MMM | Regression of sales on media + controls | Multi-period time series | "Estimate past / predict future" framing; baseline vs incremental | **Cite only** |
| Northbeam MMM | Time-series regression per channel | Dense spend/sales history | Why curve-fitting is out of scope | **Cite only** |
| Prescient | MMM + saturation curves + forecast ranges | 365 days, ≥7 spend days, ≥$50/day | Marginal vs average returns; eligibility floors; uncertainty language; "decision support" posture | **Adopt doctrine** |
| Measured | MMM calibrated by geo/audience experiments | Ability to run controlled tests | Reported ≠ incremental; calibration idea | **Reject mechanism** |
| Planful | Budget allocation with remainder + baselines | Plan amounts, segments | Remainder identity; baseline comparison; draft/final states | **Adopt accounting** |
| Allocadia / BrandMaker | Marketing investment management | Plan + actuals | Nothing beyond Planful; unverified | **Not relied on** |

---

## 2. The uncomfortable finding: our architecture is the winning pattern, taken to its limit

Three winner writeups and HackerRank's own grading guide converge on one thesis, and it is
not "use a better model."

### 2.1 What the judges say they score

HackerRank's July 2026 post is explicit: "Every submission is judged on four signals: the
code, the performance of the agent build, the AI chat transcript, and a 30-minute voice
interview." It then describes the architecture it wants to see:

> "A single LLM call is rarely the whole agent… A stronger design gives each part of the
> system a job. The code can load and normalize inputs, build context, call the agent, parse
> the response, validate the schema, enforce allowed labels, retry malformed outputs, log
> failures, and decide when a case should be flagged instead of guessed."

and, decisively for us:

> "Apply deterministic rules for cases where the model should not get the final say."

Our agent has **no** model in the scored path. That is not a gap to apologise for; it is
this instruction followed to its conclusion. The risk is that a deterministic pipeline
*looks* like a script unless the seams are visible — Section 4 exists to make them visible.

### 2.2 May 2026, #1 of 12,885 — Saai Syvendra

"One agent, one tool." A single read-only corpus tool with three modes (semantic search,
full read, grep) beat every multi-agent design. Four transferable rules:

- **Determinism by construction:** "some careful chunking so the same ticket gives the same
  answer every run."
- **Guardrail before the model:** "So I put the injection check *before* the model."
- **Citation integrity:** "a citation only counts if the agent actually opened that file
  during the turn." A citation not traceable to a read is a fabrication.
- **Calibrated abstention:** "An agent that knows what it doesn't know is the one you can
  actually put in front of customers."

Rule three is portable and we do not yet enforce it: every evidence ID in a row must appear
in the set of IDs that case actually read.

### 2.3 June 2026, #1 of 15,295 — Sristee Shrivastava

The most useful number in this entire lane:

> "In the final breakdown, my interview score (25.2 out of 30) was a larger differentiator
> between me and the next two finishers than my code score was."

Code scores were within half a point of each other. The build gets you into the room; the
defence decides rank. She also names the failure mode our deterministic design avoids:
"A brilliant model output with no defensible reasoning behind it scores worse than a modest
output you can explain with total precision."

Operational pattern worth considering only if a measured need justifies it: **checkpoint per
unit of work** — "Every run now writes a checkpoint file after each claim completes." The
current plan instead requires per-case isolation, atomic output, and progress logging; resume
or cache behavior remains conditional on its recorded runtime/crash trigger and must not be
described as implemented before it exists.

### 2.4 June 2026, #3 of 1,773 — Swayam Mishra

The clearest statement of the pattern in the whole corpus:

> "Let the model describe what it sees. Let plain code make the actual decision."

His pipeline is `PREP (code) → LOOK (model) → DECIDE (code)`. Ours is `PREP (code) → DECIDE
(code)`. He also publishes his score breakdown, which is the best available evidence about
where points actually live:

| Stage | His score | Rank | Reading |
| --- | --- | --- | --- |
| Technical review (code) | 27.6 / 30 (best 27.9) | 2nd of 1,773 | Discipline is enough to win this stage |
| Chat transcript | 9.8 / 10 (best 9.9) | 2nd (tied) | Process visibility is cheap points |
| Interview | 21.3 / 30 (best 26.7) | 120th | The real separator |
| Output | 11.4 / 30 (best 18.6) | 511th | Model quality, hardest to move |

Two mechanisms transfer with zero dependencies:

- **Structural constraints beat hopeful ones.** "A rule like 'history can add caution but
  must never flip the verdict' is usually enforced with a polite line in a prompt. Here it is
  enforced by leaving history fields out of the record the decision code reads." Our
  equivalent: the funding gate should not be able to see fields it is not allowed to use.
- **Prove the input matters.** "blank-drop (replace the image with a blank one and the
  verdict must collapse to 'not enough information')". Ours: delete the primary-metric
  record and the case must become unfunded, not silently funded on secondary evidence. That
  is a one-line test with real teeth.

### 2.5 October 2026, top 5% — the contract-cleanliness pattern

The ghost-data agent reports "3,059 steps; 0 contract errors" across 518 requests. The
headline is not accuracy; it is that a full run produced **zero** contract errors and a
published cost figure. Our equivalent claim: 500 rows, zero violations, byte-identical
rerun, honest zero-cost line.

### 2.6 Synthesis

The rubric rewards visible stages, deterministic gates, abstention over guessing, and
full-dataset evidence — and punishes one function that emits a CSV, model output written
straight through, confident wrong answers, and "it worked on the cases I looked at". We
score well on the first three and need the manifest, reasons, and interview map to prove
the rest.

---

## 3. Open source: borrow the formulation, refuse the dependency

### 3.1 Allocators — what an LP would have told us

Every serious allocator in this space solves the same three-part problem: a fixed budget, a
response curve per channel, and bounds. Meridian's documentation states the default
scenario exactly: "for a given budget, you can find the optimal allocation across channels
and tactics to maximize the return on investment (ROI)", with a flexible-budget variant and
per-channel lower/upper limits. Robyn's allocator "returns a new split of media variable
spends that maximizes the total media response", with a "Maximum response" scenario that
takes a total budget and "media-level constraints".

The machinery is standard: `scipy.optimize.linprog` is "Linear programming: minimize a linear
objective function subject to linear equality and inequality constraints"; PuLP is "an linear
and mixed integer programming modeler"; OR-Tools ships the same solver wrappers.

We ship none of them, for two reasons:

- PuLP's docs open with "**CBC is not bundled with PuLP**" — dependency plus solver binary
  is exactly the clean-room failure the build constraints forbid.
- Our problem is not continuous: candidates are whole placements with a hard cost and a hard
  cap, so the optimum is a bounded selection, not a fractional split. A greedy pass with a
  documented ordering key is both correct and readable.

But the **vocabulary** is free and it is worth a lot in the interview:

1. **Bounds.** Every candidate has `0 ≤ x ≤ min(scope_cap, ad_limit, remaining_budget)`. We
   already compute this; naming it "the bound" costs nothing.
2. **Binding constraints.** `linprog` reports "marginals (AKA dual values / shadow prices /
   Lagrange multipliers) and residuals (slacks)". We cannot report a shadow price, but we can
   report *which* of the three caps was binding for each funded ad. That single label turns
   "we funded it" into "we funded it because the ad's own limit bound first, not the budget"
   — an answer a judge can check against the data.
3. **Target-efficiency mode.** Robyn's second scenario funds only what clears a ROAS/CPA
   target rather than maximising total response. Our `meets_limit` gate is the same idea in
   boolean form. Naming the correspondence shows we know which family our rule belongs to.

### 3.2 Evaluators — the shape, not the judge

**Inspect** (UK AI Security Institute) is the cleanest model: "Composable building blocks —
datasets, agents, tools, and scorers", plus "a web-based Inspect View tool for monitoring and
visualizing evaluations." Its decomposition — *dataset + solver + scorer, logs as a
first-class artifact* — is exactly what a 500-case evaluator should be.

**DeepEval** supplies the metric vocabulary but not the implementation: "Almost all
predefined metrics on deepeval use LLM-as-a-judge", and trajectory metrics "analyze the
complete ordered chain of decisions and actions captured through LLM tracing." It does offer
a deterministic escape hatch ("Make deterministic metric scores possible (when using
DAGMetric)"), which confirms the direction: deterministic scoring is a supported mode, not a
compromise.

**promptfoo** contributes the sharpest single line for our purposes: `max-score` "provides
objective, deterministic selection based on quantitative scores from other assertions",
explicitly contrasted with LLM judgment. Preference order for our evaluator: deterministic
assertion > rubric applied by code > model judgment. We stop at level one.

The transferable design: our evaluator should be

```
dataset (500 cases)  +  solver (replay the agent's recorded trace, no re-derivation)  +  scorer (Evidence / Reasoning / Decision)
```

Replaying the trace rather than re-running the agent matters: verdicts become reproducible
even if the agent changes, and the evaluator cannot accidentally disagree with the artifact
it is grading.

### 3.3 Traces — one schema, four consumers

LangGraph contributes the checkpoint concept ("Checkpointers persist a thread's graph state
as checkpoints"). The OpenAI Agents SDK contributes the record: "Every run can emit a
structured record of model calls, tool calls, handoffs, guardrails, and custom spans", where
"a span represents a single operation within a trace". Langfuse contributes consumption:
traces "include all LLM and non-LLM calls, including retrieval, embedding, API calls", and
evaluation accepts code alongside judges. OpenTelemetry's GenAI conventions now live in their
own repository — the schema is a standard, not a vendor artifact.

We ship none of these. We ship the *shape*: one JSONL, one object per case, named steps with
durations and counts, consumed unchanged by the checker, the evaluator, and the usage
report. Minimal viable version:

```json
{"case_id":"...","as_of":"...","steps":[
  {"step":"load_brief","ms":3},
  {"step":"evidence_query","sql":"...","rows":7,"ids":["..."]},
  {"step":"gate","funded":3,"excluded":[{"id":"...","reason":"SECONDARY_LIMIT_FAILED"}]},
  {"step":"allocate","binding":[{"id":"...","cap":"ad_limit"}]}],
 "decision":{"allocated_usd":1200,"unallocated_usd":300},"model":null,"tokens":0}
```

That is the whole "production feel" argument in one object, and it costs a day.

---

## 4. Ranked: what we can actually add

Ordered by expected score movement per hour of work. "Signal" uses the four judged
artifacts. Effort: S ≈ under an hour, M ≈ half a day, L ≈ multi-day.

| # | Feature | Where it comes from | Feasible | Signal | Effort | Call |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Per-case trace JSONL (named steps, row counts, IDs read, timings) | Langfuse/Agents SDK spans; HackerRank "each part a job" | today | Code, Interview | S | **Must** |
| 2 | Binding-constraint label per funded ad (scope cap / ad limit / budget) | LP shadow prices (scipy docs) | today | Output, Interview | S | **Must** |
| 3 | Exclusion reason taxonomy (`NO_PRIMARY`, `LIMIT_FAILED`, `CAP_ZERO`, `BUDGET_EXHAUSTED`, `SCOPE`) | Performance Planner $0; Prescient eligibility floors | today | Output, Interview | S | **Must** |
| 4 | Citation integrity assertion: cited IDs ⊆ IDs read in that case | Saai's "citation only counts if opened" | today | Output, Code | S | **Must** |
| 5 | Budget identity + remainder as explicit per-case fields, asserted | Planful "Total Budget vs. Allocated" | today | Output, Code | S | **Must** |
| 6 | Deterministic rerun proof (hash → rerun → diff) as one command | Saai "same answer every run" | today | Code, Transcript | S | **Must** |
| 7 | Checker "teeth" tests: mutate a row, prove the checker fails | promptfoo assertions; HackerRank "did one bad row break the run" | today | Code | S | **Must** |
| 8 | Run manifest: input hashes, row counts, wall time, git SHA, Python version | Inspect logs; reproducibility norm | today | Code, Interview | S | **Must** |
| 9 | Usage report as an architecture statement (0 tokens, 0 cost, N queries, N rows scanned) | Contract; Meridian "models calculate, AI interprets" | today | Code, Interview | S | **Must** |
| 10 | Evaluator as dataset + trace replay + scorer, per-case verdict rows | Inspect task/solver/scorer; DeepEval trajectory | today | Code, Output | M | **Must** |
| 11 | Documented ordering key (primary metric, then cost efficiency, then stable ID) | Meridian mROI; Prescient "highest ROAS ≠ most value" | today | Output, Interview | M | **Worth** |
| 12 | Near-miss board in the trace: what each runner-up would need to qualify | Meridian fixed/flexible scenarios; Prescient decision support | today | Interview | M | **Worth** |
| 13 | Deterministic confidence label from evidence completeness rules | Prescient "estimates, not guarantees" | today | Output, Interview | M | **Worth** |
| 14 | Baseline vs recommendation scenario block (fund-by-metric, no caps) | Planful baseline; Meridian scenarios | today | Interview | M | **Worth** |
| 15 | Interview map in README: likely judge question → file/function | HackerRank interview section | today | Interview | S | **Worth** |
| 16 | Limitation register (reported ≠ incremental; no time series; no experiments) | Northbeam/Prescient/Measured | today | Interview, Transcript | S | **Worth** |
| 17 | Saturation / response-curve fitting | Robyn, Meridian | post-lock | Output (uncertain) | L | **Later** |
| 18 | LP/MILP allocator | OR-Tools, PuLP, scipy | post-lock | Code | M | **Later** |
| 19 | LLM creative inspection (copy/image/video judgement) | Agent-framework patterns | post-lock | Output | L | **Later** |
| 20 | Hosted tracing (Langfuse/LangSmith) | Langfuse | post-lock | Code | S | **Later** |

**The must-have list is deliberately boring.** Nine of the ten cost under an hour and none
change a single allocation decision; they change how legible the decisions are, which is what
the code, interview, and transcript signals measure. Given that the prior lane validated
cutoff, cap, and gate on 37/37 and 59/59 samples, the marginal hour belongs to provenance,
not more allocation logic.

**Items 11–14 are where output quality could still move**, ranked lower only because they
risk perturbing a validated rule set. If one changes an allocation, re-validate it against
the samples before lock; if it only annotates, it is free.

### Reject list, with reasons

| Rejected | Why it does not fit |
| --- | --- |
| Real-time budget pacing (Meta Advantage+) | Requires a live delivery signal and a feedback loop; we answer once, offline, per request |
| Incrementality / geo experiments (Measured) | We cannot run a test; the request is a one-shot decision with a stated `as_of` |
| Multi-touch attribution (Northbeam) | No user-level journeys in the evidence stores; and MMM vendors themselves position MTA as the wrong tool for cross-channel budget questions |
| LLM-as-judge evaluator (DeepEval default) | Non-deterministic, needs an API key, and would make verdicts unreproducible — the opposite of what the evaluator is for |
| Agent frameworks (LangGraph, Agents SDK, CrewAI, AutoGen) | There is no LLM loop to orchestrate; importing a graph runtime to run four deterministic stages is pure liability |
| Platform-reported ROAS as ground truth | Both Northbeam and Prescient warn that platform attribution and incremental contribution answer different questions; treating reported numbers as causal would be a reasoning error the evaluator should catch |

---

## 5. What makes this feel like a production marketing-budget agent

Not "an LLM that talks about budgets." Seven properties, each with the artifact that proves
it, checkable without reading the whole codebase.

| Property | What it looks like here | Proof artifact |
| --- | --- | --- |
| **Decision trace** | Every case shows the same stages in the same order, with counts | `trace.jsonl` |
| **Evidence provenance** | Every cited record ID was read in that case, at or before `as_of` | `cited ⊆ read` assertion |
| **Guardrails that cannot be talked out of** | Gate reads only confirmed fields; caps computed before allocation | gate function + tests |
| **Explicit abstention** | Unfunded is a decision with a reason code, not a blank | reason taxonomy |
| **Reproducibility** | Same inputs → byte-identical CSV, proven by hash | `verify_rerun` command |
| **Accounting identity** | allocated + unallocated = remaining budget, asserted per case | identity check |
| **Honest cost** | 0 tokens, $0.00, and the count of deterministic operations instead | usage report |

Two more that are specific to *budget* work rather than agents in general: **binding
constraints, named** (a planner can say *which* limit bound the decision) and **reported
versus incremental, stated** (a production budget agent never claims its input is causal).

### Questions a judge will ask, and where the answer should live

| Likely question | Where the answer is |
| --- | --- |
| "Why did this ad get $0?" | `excluded[].reason` in the trace |
| "Why did this one get exactly this amount?" | `binding.cap` + the cap arithmetic |
| "How do you know the evidence existed at `as_of`?" | `reported_on` filter + read set |
| "What happens if a brief is ambiguous?" | gate + reason code, plus the limitation register |
| "Is this reproducible?" | hash + rerun diff |
| "What would you do with more time?" | roadmap table in this lane, items 17–20 |
| "Why no LLM?" | HackerRank's own "deterministic rules where the model should not get the final say" |

That last row is the argument to rehearse. The temptation is to apologise for having no
model. The evidence says the opposite: the #3 finisher's strongest stages were code and
transcript, both won by discipline, and the #1 finisher's differentiator was the interview,
not the model.

---

## 6. What does **not** fit a 500-row offline batch task

Worth stating plainly, because half the commercial landscape assumes otherwise.

1. **No time dimension per request.** Each request is one decision at an `as_of` date. MMM
   wants a dense spend/sales series; Prescient's own floor is seven non-zero-spend days in
   365 at $50/day average. Any curve fitted per request would be invented.
2. **No experiment.** Incrementality needs a control group, and a batch job cannot create one.
3. **No feedback.** Platform planners re-optimise continuously; we answer once and are graded.
4. **No unit economics layer.** ROAS targets, CAC ceilings, and margin data are not in the
   briefs. Any "efficiency" rule must be built from what is stated, or it is fiction.
5. **Zero dependency budget.** A clean-room run cannot install a solver, and a deterministic
   rerun cannot tolerate a stochastic optimiser.

The correct posture is not to simulate these capabilities. It is to be the best possible
*one-shot, evidence-bounded allocator* and to say precisely where its epistemic limits are.
That is also what the strongest commercial documentation does: Prescient's page is largely a
list of what its model cannot know.

---

## 7. Source quality and gaps

- **High confidence:** Google Ads Help, Prescient help docs, Planful help docs, Meridian
  docs, PuLP/scipy docs, Inspect docs, HackerRank blog, the three winner writeups.
- **Medium confidence:** Meta Advantage+ help page (would not load; indexed snippet), Robyn
  CRAN snippets, LangGraph/Agents SDK snippets, promptfoo snippets, DeepEval docs. The
  lane-specific evidence export is unavailable here; confidence labels remain author
  assessments requiring source-level review.
- **Not verified, not used:** Allocadia, BrandMaker, LightZero, Ailytics, Mutinex, Sellforte,
  Analytic Partners, Ekimetrics. Recast is referenced but evidenced via Meridian.
- **Deliberately absent:** any benchmark number attributed to a vendor. None publishes a
  figure that transfers to this dataset, and inventing one would poison the evidence file.

**Bottom line for the build.** The allocation logic is already validated; do not spend the
remaining hours making it cleverer. Spend them making it *visible*: trace, binding
constraints, reason codes, citation integrity, rerun proof, manifest, honest usage report,
and an interview map. That is the difference between a correct CSV and a submission that
reads like a production marketing-budget agent — and it is the difference the rubric
actually pays for.
