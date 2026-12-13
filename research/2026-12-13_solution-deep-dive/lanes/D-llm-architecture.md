# Lane D — Reasoning and LLM Architecture With No API Key

**Question.** If we ship with no LLM key, what happens to "reasoning"? How do agents actually work in production? And which model shape is better at each step — a decision-style API like Gemini's Decisions endpoint, an ordinary single-pass model with structured output, or a combined architecture?

**Short answer.** Reasoning does not require a language model. In this task, reasoning can be decomposed into *parse → retrieve → constrain → search → verify → explain*, with code handling SQL retrieval, explicit constraints/cutoffs, allocation, and executable checks. Language models can help with unstructured creative evidence or prose, but no model belongs in the scored allocation path under the participant's current decision. This is the proposed architecture, not an implementation claim: observable retrieval/planning/checking stages and an advisory seam that remains off and makes zero calls. No solution code has been produced yet.

---

## 1. Production Anatomy

### 1.1 The word "agent" hides two different machines

Anthropic's widely cited taxonomy draws the line precisely: *"Workflows are systems where LLMs and tools are orchestrated through predefined code paths"* (Anthropic, "Building effective agents", 2024-12-19). An agent, by contrast, lets the model direct its own process and tool use. The same article's practical advice is blunt: *"When building applications with LLMs, we recommend finding the simplest solution possible, and only increasing complexity when needed."*

Both major 2026 agent frameworks encode that split rather than hiding it. Google's ADK sells itself with the line *"Weave deterministic code with adaptive AI reasoning"* (ADK docs). LangGraph describes its graphs as something you can *"mix deterministic steps with LLM-driven steps in the same graph"* (LangGraph overview). Neither says "give the model the whole job". The framework vendors converged on the same architecture because production forced them to.

So the anatomy of a production agent is roughly:

1. **A typed state object** — the thing that survives between steps (request, evidence, candidate set, budget, decisions).
2. **Tool contracts** — functions with schemas, not prompt strings. The OpenAI Agents SDK describes its primitives as *"Agents, which are LLMs equipped with instructions and tools… Handoffs… Guardrails, which enable validation of agent inputs and outputs"* — validation is a first-class primitive, not an afterthought.
3. **A control loop with a stop condition** — ReAct-style interleaving of *"reasoning traces and task-specific actions"* (ReAct, arXiv 2210.03629) is the canonical shape, but production loops add step caps, budgets and termination checks.
4. **Durable execution and checkpoints** — a crash mid-run resumes rather than restarts (LangGraph's durable-execution pitch).
5. **Retry policy with jitter and idempotency** — AWS's Builders' Library is direct: *"Retries are 'selfish.' In other words, when a client retries, it spends more of the server's time to get a higher chance of success"*, and independent per-layer retries can raise database load *"243x"*. The fix is idempotent APIs (*"they can be safely retried"*) plus jittered backoff. Stripe states the contract: with an idempotency key, *"if a connection error occurs, you can safely repeat the request without risk of creating a second object."*
6. **Observability** — OpenTelemetry maintains GenAI conventions for *"spans, metrics, and events for GenAI clients, MCP… and provider-specific conventions"*. A model call without a span, model id, token count and prompt hash did not happen.
7. **Evaluation as a regression suite** — OpenAI's guidance states it plainly: *"Generative AI is variable. Models sometimes produce different output from the same input, which makes traditional software testing methods insufficient for AI architectures."*
8. **Deployment safety** — e.g. *"rainbow deployments to avoid disrupting running agents"* (Anthropic, 2025-06-13).

### 1.2 What production actually costs, and why variance is the real enemy

Anthropic's multi-agent research system (2025-06-13) gives the useful numbers. A lead-agent/subagent setup *"outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval"*. The bill: *"agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats."* The diagnostic: *"token usage by itself explains 80% of the variance, with the number of tool calls and the model choice as the two other explanatory factors."*

Variance is not a tuning detail. The same team notes *"Agents make dynamic decisions and are non-deterministic between runs, even with identical prompts"*, and that *"Even with identical starting points, agents might take completely different valid paths to reach their goal."* Thinking Machines measured the mechanism underneath: sampling 1000 completions at temperature 0 from one prompt produced *"80 unique completions, with the most common of these occuring 78 times"* (Thinking Machines, "Defeating Nondeterminism in LLM Inference", 2025-09-10). The cause is not temperature; it is batch-dependent kernel behaviour. Fixing it requires batch-invariant kernels — an infrastructure project, not a prompt tweak.

Engineering implication, stated as a rule: **any number that must reconcile cannot be produced by a sampling process.** A budget that must sum to the dollar, a status that must be one of four legal strings, a case id that must exist — these are invariants. Invariants belong to code. Prose, rankings, and "which of these two rationales is clearer" belong to models.

### 1.3 Structured output is a formatting guarantee, not a correctness guarantee

The most over-trusted primitive in 2026 is JSON-schema output. OpenAI's own documentation kills the misconception: *"Your application still needs to handle refusals, incomplete responses, and API errors, and validate any business rules that the schema does not express."* Gemini's structured-output docs make the same, weaker promise — the model will *"adhere to a provided JSON Schema"*. Adherence to a schema says nothing about whether the `amount` is affordable, whether the `campaign_id` exists, or whether the metric was computed at the right cutoff.

Production code therefore puts a validator *behind* the model: schema in, business rules after, deterministic fallback when either fails.

### 1.4 The reframe for this task

Our allocator is an agent in the structural sense: it perceives (request + evidence store), acts (query, compute, allocate), and verifies (checker, budget identity, secondary limit) in a loop that repairs itself. What it does not do is use a sampled model to decide. The intelligence lives in the domain model and the gates — where production puts it when correctness is auditable.

---

## 2. Reasoning Without an LLM

### 2.1 Decompose the word

"Reasoning" is not one capability. In this task it decomposes into six operations, each with a classical implementation:

| Operation | What it means here | Deterministic tool |
| --- | --- | --- |
| Parse | Read request fields, brief, objectives | Typed CSV/schema load + validation |
| Retrieve | Pull campaigns, comparisons, metrics by `as_of` | SQL over SQLite |
| Constrain | Eligibility, market/channel scope, caps, cutoff | Predicate functions + unit tests |
| Search | Choose the funded set and amounts | Integer program / bounded enumeration / greedy + repair |
| Verify | Budget identity, caps, secondary limit, IDs | Assertions + contract checker |
| Explain | Turn the decision into a rationale | Templates over the decision record |

Only the last one produces natural language, and even that can be templated. Nothing in the first five requires a model.

### 2.2 The strongest evidence: offload the solution step

PAL (arXiv 2211.10435) is the cleanest statement of the principle: it *"uses the LLM to read natural language problems and generate programs as the intermediate reasoning steps, but offloads the solution step to a runtime such as a Python interpreter."* The reported gain is *"+15% absolute over PaLM-540B CoT on GSM8K"*. The improvement came from *moving arithmetic out of the model*, not from a better model. Our allocation is arithmetic plus rules; there is no reason to route it through a token stream.

The mirror-image evidence is about self-correction. The self-refine literature is often cited as "models can fix themselves"; the abstract of arXiv 2310.01798 says the opposite: *"LLMs struggle to self-correct their responses without external feedback, and at times, their performance even degrades after self-correction."* External feedback is the active ingredient. The planned verifier would check exact invariants such as the budget identity, cap formula, secondary-limit status, and output contract. These checks can establish invariant compliance; they do not by themselves prove semantic correctness or convergence.

### 2.3 Brittleness under irrelevant detail

GSM-Symbolic (arXiv 2410.05229) shows why business rules must not be left to a model's reading comprehension: *"Adding a single clause that seems relevant to the question causes significant performance drops (up to 65%) across all state-of-the-art models, even though the clause doesn't contribute to the reasoning chain needed for the final answer."* A brief with an irrelevant market note, a stale campaign name, or a secondary limit expressed in different units is exactly that kind of clause. Code does not get distracted; it either matches the predicate or raises.

### 2.4 The search step is small enough to solve exactly

The scored workload is 500 requests over 30 campaigns, with three objective families (418 `cost_per_outcome`, 52 `net_value`, 30 `max_confirmed_outcomes`) and a per-request budget. The eligible scope set per request is small. That makes the allocation step a bounded integer problem, not a heuristic guess:

- **Model it in integers.** CP-SAT *"works over the integers"* and returns *"statuses like OPTIMAL, FEASIBLE, INFEASIBLE, MODEL_INVALID, or UNKNOWN"* (Google OR-Tools docs). Integer modelling removes float drift from money.
- **Treat `UNKNOWN`/`INFEASIBLE` as legal outcomes.** "No supported spend" is a valid answer and is explicitly allowed by the task. A solver that must always return a number will invent one; a solver allowed to return `INFEASIBLE` will not.
- **Keep a reconciliation invariant.** `sum(allocations) + unallocated == budget`, to the cent, checked every run. This single assertion catches more bugs than any prompt.
- **Prefer the simplest exact search.** Rank scopes by metric, allocate in rank order under each cap, stop at budget exhaustion, repair if the secondary limit is violated. Greedy is acceptable *because* the verifier is exact and the instance small; if a case fails, escalate to CP-SAT, not to a model.

### 2.5 What deterministic reasoning cannot do

Honesty is part of the architecture. Code cannot read a video creative and judge whether the hook matches the audience; it cannot decide that two differently worded campaign names refer to the same concept; it cannot write a rationale that sounds like a strategist. Those are real gaps. The design response is not "therefore use a model everywhere" — it is to name the gap, keep it out of the scored path, and gate any future model use behind measured benefit (Section 7). With no key, the gap simply stays open and is disclosed.

---

## 3. Model Comparison

Four general model-use shapes are compared conceptually. No provider pricing comparison is made because a dated price ledger is not included in this research bundle.

| Shape | Mechanism | Output contract | Determinism | Cost evidence | Best at | Failure mode |
| --- | --- | --- | --- | --- | --- | --- |
| **Decision / judgment API** | Typed judgment or classification response | Provider-dependent | Remote-model variance and provider-specific behavior | Not compared: no verified dated pricing evidence in this research bundle | Potentially bounded branching/routing, if verified for the chosen provider | Wrong judgment presented confidently; provider-specific contract |
| **Single-pass structured output** | One completion constrained to a JSON Schema | JSON object | Model-dependent; schema compliance is not business correctness | Not compared: pricing is time-sensitive and no verified dated price ledger is included | Extraction, summarisation, first-draft prose | Schema-valid but semantically wrong; refusal/incomplete paths |
| **Multi-pass reasoning model** (thinking budgets, long CoT) | Many internal tokens before an answer | Free text or JSON | Low, and cost variance is high | More tokens per call than a one-pass request; no cost estimate made here | Ambiguous, multi-constraint problems with no exact solver | Higher and less predictable spend; gains may be difficult to audit |
| **Combined hybrid** (deterministic core + model advisor + judge) | Code owns state, math and gates; model advises at named seams | Code-owned artifacts; model output is advisory | Bounded if the seam is bounded | Core has no model-call cost; any future seam cost is provider- and usage-dependent, not estimated here | Systems that must be correct *and* handle unstructured input | Ops burden: two failure domains, cache/ledger/fallback plumbing |

### 3.1 Typed decision interfaces: a provider-specific question

This research bundle does not contain a verified primary-source record for a specific provider Decisions API or its claimed calibrated-probability/zero-output-token behavior. Treat that product-specific comparison as unverified and do not rely on it for implementation or purchasing decisions.

As a general design hypothesis, a typed classification interface may suit a branch better than free-form generation, while no model interface is appropriate for an allocation amount. The specific provider API behavior remains unverified here; any such product comparison requires primary-source verification.

### 3.2 Single-pass vs multi-pass

Single-pass requests generally involve fewer model interactions than multi-pass workflows, but this bundle does not establish provider-specific cost or latency comparisons. Multi-pass methods may help on open-ended tasks; they are not a substitute for exact, tested arithmetic in a 500-row allocation contract. No token-multiplier, benchmark gain, or spend estimate is asserted here without a dated source record.

### 3.3 Where "combined" is actually correct

An advisory seam is a possible future target, not an active implementation. The current participant decision is deterministic-only scored execution, with one thin interface stub off by default. No code or provider integration has been built. Activation remains a post-lock option gated by a measured baseline improvement, validation, fallback, and honest usage reporting.

**Per-step verdict in one line:** deterministic code owns money, eligibility, and the output contract; a typed or structured model call is only a future candidate for bounded language tasks, subject to the project’s activation gate. Today’s scored path makes no model calls.

---

## 4. Per-Step Decision Matrix

The pipeline has fifteen steps. Ownership follows from whether a step's output is an invariant.

| # | Step | Owner today | Why | If a model were allowed | Gate |
| --- | --- | --- | --- | --- | --- |
| 1 | Load brief + request row | Code | Schema and types | — | — |
| 2 | Validate request fields | Code | Reject malformed input deterministically | — | — |
| 3 | Retrieve evidence (SQLite) | Code | `as_of` cutoff, joins, provenance ids | Model may *propose* a query; code executes it | Read-only, parameterised, row-capped |
| 4 | Resolve cutoff (`reported_on <= as_of`) | Code | Single definition, testable | — | — |
| 5 | Compute primary metric | Code | Arithmetic; three objective families | Never | — |
| 6 | Completed-comparison readout | Code | Determinism, significance rules | Never | — |
| 7 | Enumerate eligible scopes | Code | Market/channel/audience legality | Never | — |
| 8 | Allocate budget | Code | Money must reconcile | Never | — |
| 9 | Secondary-limit status | Code | Pass/fail plus margin | Never | — |
| 10 | Serialize output row | Code | Contract shape, ids | Never | — |
| 11 | Contract check | Code | Independent of producer | Never | — |
| 12 | Evaluator verdicts | Code + rubric; judge offline only | Must be reproducible | Judge may draft advisory verdicts | Blind rubric, logged params, never overrides checker |
| 13 | Creative inspection (copy/image/video) | **Gap** (unavailable, disclosed) | Unstructured input | Model is the only realistic reader | Only with key; output is advisory metadata, never an amount |
| 14 | Narrative rationale | Templates | Must cite real ids and amounts | Model may polish prose | Post-hoc, amount-locked, discarded on mismatch |
| 15 | Triage / routing of failures | Code | Deterministic classification | A typed decision API could be a candidate if verified for a selected provider | Off by default; measured gain required |

Three groups emerge:

**Never a model (steps 4, 5, 6, 7, 8, 9, 10, 11).** These produce invariants: a cutoff, a metric, an eligibility decision, an amount, a status, a serialized row, a verdict. A sampled process cannot own an invariant — the same reason production systems do not let a model write to a ledger.

**Model-plausible but gated (steps 3, 12, 13, 14, 15).** Query proposal, judge drafts, creative reading, prose polish, triage: each has a natural language component and each can be bounded, so model output is *input to code*, never *output to the contract*. Creative evidence (step 13) stays unread without a key, and that gap is disclosed rather than papered over with text fields.

One note on step 8: the amount is computed once, in code, then immutable. A model touching the rationale receives locked amounts as read-only facts; any drift is a hard failure — the cheapest safety property available.

---

## 5. Judge Rules

An LLM judge is an evaluator, not an oracle. MT-Bench is candid in both directions: strong judges *"can match both controlled and crowdsourced human preferences well, achieving over 80% agreement, the same level of agreement between humans"*, while the same work examines *"position, verbosity, and self-enhancement biases, as well as limited reasoning ability."*

That gives a usable operating envelope. If a judge is used, these rules apply:

1. **Deterministic checks first and authoritative.** The checker decides pass/fail; the judge never overrides it, edits an amount, or changes a status.
2. **Blind to the producer.** No model names or "candidate vs baseline" labels; present artifacts by neutral id.
3. **Rubric anchored to artifacts.** Each criterion names a field or record, so a verdict can be re-derived.
4. **Position bias controlled.** Swap order on paired comparisons, or score sides independently; report order sensitivity.
5. **Verbosity bias controlled.** Cap length, or score coverage rather than length.
6. **Self-enhancement bias controlled.** Judge with a different model family than the one that produced the artifact.
7. **Fixed verdict vocabulary.** Pass / weak / fail, with written definitions.
8. **Log everything.** Model id and version, prompt hash, temperature, seed, tokens, timestamp. A verdict without provenance is an opinion.
9. **Budget the judge.** Per-run call cap and cost ceiling; abort to deterministic verdicts on breach.
10. **Calibrate on a fixed sample.** Compare judge verdicts to hand verdicts on the 37 samples and publish agreement; below threshold, advisory-only.

What a judge is good for: detecting unsupported claims, ranking two explanations, catching a systematic omission across 500 rows, regression-watching after a code change. What it is bad for: arithmetic, eligibility, budget reconciliation. With no key, the judge is *not run at all*, and the evaluator reports that fact rather than substituting a heuristic for a verdict.

---

## 6. Interview Credibility With Zero LLM Calls

The interview risk is not "you didn't use an LLM" but that "no LLM" sounds like "no reasoning". The defence is one sentence and a stack of artifacts.

**The sentence:** *"The planned policy is deterministic; the agent structure is made visible through retrieval, constraint checks, planning branches and verification. The checker can prove contract invariants, while semantic correctness still depends on the evaluator and reviewed evidence."*

**The artifacts to have on screen:**

- **The boundary document** (`evaluation_rules.md`): code owns retrieval, metric math, eligibility, cutoffs, caps, amounts, serialization and checker verdicts; a model may only sit behind an off-by-default advisory flag.
- **Checker teeth tests.** "The checker fails when I break the budget by one cent, drop a case, duplicate an id, or move a `reported_on` past the cutoff." A checker that has never failed is not trustworthy.
- **The zero-call usage report**, stating zero model calls for this run with the manifest run id and output hash. Explicit zero beats a blank field.
- **The baseline table** (`todo.md`): 37 samples, pass counts, runtime, cost = 0 — the number any future seam must beat.
- **One end-to-end trace**: request → evidence → metric → scopes → allocation → identity check → row, every arrow citeable.
- **The failure-mode table**: missing evidence, zero eligible scopes, cap smaller than budget, secondary limit already exceeded.

**Six questions and honest answers:**

*Why no LLM?* Every output that matters is an invariant, the instance is small enough to solve exactly, and sampled models are non-deterministic between identical runs (Anthropic, 2025-06-13) and degrade under irrelevant clauses (GSM-Symbolic, 2024).

*Isn't that just a script?* The planned system has explicit retrieval, candidate evaluation, deterministic planning, checking, and per-case tracing. These are design commitments, not proof of an implemented agent loop; the source, tests, and traces must establish them after implementation.

*What would change your mind?* A measured gap: a named seam, a pre-registered rubric, a gain that survives blind review, zero contract regressions, and a cost/latency number I will publish.

*How do you handle creative evidence?* I disclose that I do not read images or video without a key, and I do not let text fields stand in for creative quality — a known limitation with a named future owner (step 13).

*Where is the intelligence?* In the domain model: cutoff definition, objective families, cap formula, eligibility rules, reconciliation identity, and the decision to leave unsupported spend unallocated.

*What about the judge?* It is offline, advisory, and currently not run. If enabled, it follows the ten rules in Section 5 and never overrides the checker.

**Anti-patterns to avoid:** claiming "no LLM" while an untracked call hides in a dependency; hand-editing a generated row; describing a heuristic as a solver; reporting a judge score without provenance; and answering "why not an LLM" with taste instead of evidence.

---

## 7. Activation Gates for the Advisory Seam

The seam exists so a future decision is cheap to test and expensive to fake. Gates are ordered; each has an artifact. Thresholds marked *(proposed)* are proposals for the participant, not measured facts.

| Gate | Requirement | Pass criterion | Artifact |
| --- | --- | --- | --- |
| **G0 — Baseline** | Zero-call run is complete and measured | 37/37 samples pass; checker green; runtime and cost recorded; usage report says zero calls | `evaluation/usage_report.md`, baseline table |
| **G1 — Gap** | A named seam with a stated hypothesis | One seam, one hypothesis, one metric, pre-registered before any call | Short design note in `todo.md` |
| **G2 — Gain** | Advisor changes decisions for the better | ≥5 of 37 samples improved under a blind rubric, **0** contract regressions *(proposed)* | Before/after table + blind review notes |
| **G3 — Contract safety** | Model output cannot reach the contract unchecked | Schema validation + id allowlist + amounts recomputed in code; mismatch ⇒ discard | Validator tests with broken fixtures |
| **G4 — Determinism & cache** | Repeatability is bounded and residual variance is disclosed | Fixed model version, temperature 0, content-hash cache, prompt hash logged; rerun variance reported | Cache hit-rate line in the usage report |
| **G5 — Cost & latency ledger** | Spend is capped and visible | Any future limits must be explicitly approved and based on verified pricing/latency evidence; no numerical cap is established by this research | Token/cost table with dated pricing source and measured latency |
| **G6 — Fallback & kill switch** | Any failure degrades to today's behaviour | Timeout, exception, refusal, rate limit, or invalid output ⇒ deterministic result; flag off by default; two-step enable | Failure-injection tests (one per failure mode) |
| **G7 — Evaluation** | The judge (if used) is calibrated and subordinate | Judge–human agreement on 37 samples ≥ 80% *(proposed)*; judge never overrides checker | Agreement table + judge provenance log |

Two rules make the gate system real. **Shadow before active**: run the seam, log its would-be output, use nothing, and compare against the locked baseline for a full run. **One seam at a time**: simultaneous seams make attribution impossible, and attribution is the point of G2.

The gates deliberately exclude "the model seems better". Every gate is a number, an artifact, or a failure injection; anything else is not ready.

---

## Recommended architecture (one paragraph)

The approved build target is a **deterministic core with a thin, disabled advisory seam**. The planned core owns parsing, retrieval, cutoff resolution, metric computation, eligibility, allocation, secondary-limit status, serialization, and checking; implementation and tests must prove each commitment. The seam stays off and makes zero calls. Any future enablement remains post-lock and requires a measured baseline-table gain, schema and ID validation, deterministic fallback, and explicit cost/usage evidence. This lane does not establish a verified provider-specific Decisions API, current model prices, or model quality on this dataset; those claims require a separate sourced review before any provider choice.

---

*Scope note: this lane does not run any model and makes no claim about measured model quality on this dataset. Exact model prices and provider-specific Decisions API capabilities are omitted because verified dated source records were not present in the bundled registry. Dataset counts (500 requests, 37 samples, 30 campaigns, objective mix 418/52/30, budget identity 37/37, cap formula 59/59) are local research measurements, not vendor claims.*
