# Implementation Blueprint — “Are the Campaigns Working?”

## Authority and scope

This is a build recommendation, not authorization to begin implementation. Do not start Phase 0R until the participant explicitly says “start Phase 0R.” `problem_statement.md`, its output guide and examples, `evaluation_rules.md`, `SUBMISSION.md`, and the participant’s recorded decisions govern if this blueprint differs.

The target is a deterministic standard-library Python batch program. It reads participant-provided requests and read-only SQLite evidence, emits one output record for each scored case, and leaves unsupported budget unallocated. No LLM is called in the scored path. Any later advisory integration is off by default and cannot change eligibility, metrics, caps, allocations, serialization, or checker verdicts.

## Phase 0R — Freeze before coding

Within the existing 60-minute gate:

1. Read the task statement, field guide, sample request/output pairs, evaluation rules, and submission instructions together.
2. Write the field-level input/output table: field name, type, source, null behavior, units, allowed values, evidence IDs, and validation rule.
3. Record a one-line default for each unresolved interpretation: cutoff date rule, scope matching, latest effective limit selection, null spend cap, pending outcomes, metric direction, secondary-limit status, allocation ordering, tie behavior, and unallocated-budget reason.
4. Surface material ambiguity to the participant; do not silently turn unknown values into zero, infinity, or a satisfied gate.
5. Freeze the contract at the Phase 0R gate. Continue only after the participant confirms the starred Phase 0R decisions.

## Minimal architecture and data flow

```text
CSV requests
  -> request parser
  -> case-scoped evidence queries (SQLite read-only, as_of bounded)
  -> eligibility + scope/limit resolution
  -> metric facts + secondary-limit evaluation
  -> deterministic planner
  -> output serializer
  -> contract checker
  -> per-case evaluator + run usage report
```

Keep modules small and aligned to those stages. Suggested file boundaries are `code/main.py` (entrypoint and orchestration), `code/evidence.py` (read-only connections and queries), `code/metrics.py` (confirmed outcome and secondary calculations), `code/planner.py` (deterministic ranking/allocation), `code/checker.py` (blocking contract validation), and `code/evaluation/` for evaluator/report generation. Avoid framework imports and speculative abstractions. The documented entrypoint remains `py code/main.py --data-dir dataset --out output.csv`.

### Evidence retrieval

Open SQLite databases read-only. Every query should receive the request’s `as_of` and case/scope context explicitly. Filter all historically reported rows to `reported_on <= as_of`, then apply settlement and completion rules from the frozen contract. Resolve ad limits using the latest applicable record by effective/reporting dates; retain considered and selected IDs. Keep peer scope records isolated from the client case. Treat `remaining_capacity` as a unit field, not USD.

Queries should return typed records and provenance, not preformatted rationale. A per-case read set records the IDs genuinely retrieved. Every output citation must be a subset of that read set and must be valid for the request’s cutoff.

### Metrics and gates

Use only confirmed, completed primary evidence for the primary metric. Apply the stated objective: lower cost per confirmed outcome, higher net value, or more confirmed outcomes, according to the task definition. Reconcile A/B comparisons for assignment validity, correct arms, and completion before attributing a difference. Do not claim causality from raw reported performance.

The secondary constraint is evaluated separately and explicitly. Funding requires the primary evidence gate and a confirmed secondary status that satisfies the requested limit. Pending or null secondary values do not pass. A failed or unknown gate produces a reasoned unfunded decision, not a fabricated metric.

Compute each candidate’s effective spend ceiling from the applicable case/scope limits, latest effective ad-limit evidence, and remaining budget. Record which constraint binds. The same amount cannot exceed any cap, and `allocated + unallocated` must equal the request’s remaining budget to the currency precision required by the output contract.

### Planner

Planner input is a set of already validated candidate facts. Rank candidates only by the frozen objective and tie rule; use cost ascending for cost-per-outcome, net contribution descending for net value, and confirmed outcome count descending for max-outcome objective, unless Phase 0R resolves a more specific contract rule. Apply explicit eligibility, quality, secondary, and cap gates before ranking. Allocate deterministically in stable order; reserve nothing for unsupported candidates. Put the reason code and binding cap in the decision trace.

Do not add a solver library unless the contract demonstrates coupled constraints that the deterministic planner cannot represent simply. Any future solver comparison must hold dataset, constraints, and correctness checks constant.

## Trace and explanation contract

Emit one structured trace row per case. It should include:

- case/request identifier and normalized request facts;
- detected features and selected deterministic branch;
- evidence query stages, records read, and records cited;
- excluded candidates with stable reason codes;
- metric facts with source IDs and calculation inputs;
- primary and secondary gate results;
- applicable caps and binding constraint;
- allocations, unallocated amount, reconciliation result;
- deterministic operation counts, output hash, and any warning.

Human-readable rationale should be rendered from these fact slots. The rationale is not a second source of truth. Never paraphrase into a claim, identifier, amount, or date that is absent from the validated fact set.

## Testing and evaluation gates

Use shipped `unittest`; pytest may be used locally but is not a clean-room requirement.

1. **Unit tests:** parsing, date cutoff, latest-effective selection, null handling, metric arithmetic, objective ordering, gate behavior, cap arithmetic, stable serialization.
2. **Sample regression:** reproduce all provided worked examples without hand-editing output.
3. **Rare-family fixtures:** threshold gate, booking deadline, shared cap, placement review, peer isolation, signed contribution, multi-arm test, pending settlement, creative/video/language cases, zero-outcome evidence, and capacity units.
4. **Broken-fixture teeth tests:** deliberately introduce wrong headers, duplicate/missing cases, invalid JSON, future evidence, unsupported evidence IDs, failed secondary status, over-cap allocations, and budget mismatch; each must fail in the appropriate checker.
5. **Checkpoint-grade proof:** execute sample mode and prove the three documented tools work in a clean subprocess before the full scored run.
6. **Full-run blocking order:** deterministic checker on 500 cases; per-case Evidence/Reasoning/Decision verdicts; usage report matching that exact run. Fix code and regenerate output when a failure occurs; never edit output rows by hand.
7. **Reproducibility:** rerun from a clean process and compare output bytes/hash and trace coverage. Report environmental differences rather than claiming deterministic identity if any exist.

Checker-code mutants are a development-only aid, not a gate. Do not invent IDs or add a fixture that fabricates evidence. Resume/cache machinery is added only if a measured runtime, crash, or baseline-table result justifies it.

## Usage and LLM boundary

The scored build reports zero model requests, zero tokens, and zero model cost. Count deterministic cases, queries, evidence rows, and elapsed time separately. The advisory seam stays off and thin. If an API key becomes available after the baseline is measured, only consider a typed advisory call for ambiguity or creative semantics; validate its output against enums, known IDs/numbers, and fact slots; cache by content hash; log token/cost; and fall back deterministically. No model may override a gate or amount.

## Packaging and delivery

Follow `SUBMISSION.md` and `agent_trace_instructions.md` only after a valid checkpoint-grade run. Before packaging, inspect the exact file list and sizes, scan for secrets, export the required trace, and reconcile evaluation and usage reports to the submitted output. Keep `dataset/`, `log.txt`, generated outputs, traces, and staging files out of version control as documented. Ask the participant before packaging, upload, finalization, or any red-gate waiver.

## Phase sequence

| Phase | Deliverable | Gate evidence |
| --- | --- | --- |
| 0R | Frozen field-level contract and recorded defaults | Participant confirms ★ decisions; field-level contract complete before Phase 2 serializer |
| 1 | Deterministic tools core and thin end-to-end slice with routing trace | G1 hand-traced tool records and CLI subprocess checks |
| 2 | Planner v1, metrics, allocation and serializer on samples | G2: all 37 sample rows, semantic agreement, rare-case diagnostics, clean-room smoke and runtime estimate |
| 3 | Creative/comparison logic and the single off-by-default advisory seam | G3: evidence-backed sample claims and seam-off/`--llm on` refusal checks |
| 4 | Contract checker and stdlib tests | G4: checker green on valid samples and red on broken fixtures; evaluator rejects a decision-wrong fixture |
| 5 | Per-case evaluator and interview defense | G5: 500 verdicts on full run, sample verdict review and timed mock interview |
| 6 | Full 500-case output, manifest and usage report | G6: checker, evaluator, usage reconciliation and byte-identical rerun |
| 7 | Candidate package and checkpoint review | G7: inspected allowlist ZIP, clean-room rerun, secrets check and participant file review |
| 8 | Upload, finalization and interview | Separate explicit participant confirmations; status read-back and interview completion |

## Principal risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Scored templates exceed sample coverage | Census-driven tests and explicit feature routing |
| Future-reported or pending evidence leaks into decisions | Central cutoff filter plus checker and fixtures |
| Arbitrary limit row changes the cap | Latest applicable row resolution with trace |
| Peer scope contaminates client evidence | Explicit scope partition and isolation tests |
| LLM makes unsupported claims | No scored calls; optional seam off and fact-validated |
| CSV appears correct while evidence is invalid | Independent checker validates provenance and constraints |
| Last-minute packaging error | Early checkpoint-grade proof; exact-file review before upload |
