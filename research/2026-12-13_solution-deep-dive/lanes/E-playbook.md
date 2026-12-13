# Lane E — Production Build, QA, and Delivery Playbook

## Decision

Build the smallest complete, auditable batch agent that satisfies the actual output contract. The implementation target is standard-library Python with SQLite read-only access and deterministic decisions. The current model boundary is off; an LLM is not needed to calculate or validate a constrained allocation. The full build contract is in `../blueprint.md`.

## Build order

1. **Freeze contract (Phase 0R).** Transcribe all request/output fields, null behavior, units, objective direction, cutoff, eligibility, caps, secondary checks, tie behavior, CLI defaults, trace schema, and manifest schema. Ask about unresolved material ambiguity; do not silently invent defaults. Record participant-confirmed starred choices before Phase 2.
2. **Prove a vertical slice.** One request should flow from CSV parsing through read-only retrieval, deterministic metric calculation, planner, serialization, trace, and checker. Run the documented CLI in a separate process.
3. **Complete evidence logic.** Centralize cutoff filtering. Resolve latest effective limits and distinguish USD from units. Preserve peer isolation, comparison assignment validity, settlement state, and provenance read sets.
4. **Test before scaling.** Unit tests for pure functions; all worked samples as regression tests; focused rare-family and combined-feature fixtures based on the census; broken fixtures for every blocking checker invariant.
5. **Run full batch.** Generate output from code, then run checker, evaluator, and usage report in that order. Rebuild output after every fix; never hand-edit generated rows.
6. **Prove clean-room repeatability.** Run documented commands with a clean subprocess environment. Compare output hash, case coverage, and trace coverage; retain the actual command and results.
7. **Stage and review.** Validate exact package contents, sizes, trace export, evaluator verdict count, usage reconciliation, and secrets. Packaging/upload/finalization still require the participant’s explicit confirmation.

## Quality gates

| Gate | Minimum evidence to advance |
| --- | --- |
| G0R | Participant confirms ★ decisions; field-level contract and required defaults are frozen before Phase 2 serialization |
| G1 | Tool hand-traces and CLI subprocess checks pass; small end-to-end slice records routing/evidence |
| G2 | All worked samples and semantic agreement pass; rare-family diagnostics and runtime estimate are reviewed |
| G3 | Creative/comparison claims cite retrieved records; proposed-test arithmetic is checked; seam remains off |
| G4 | Checker passes valid samples and rejects every blocking broken fixture; evaluator rejects a decision-wrong but contract-valid fixture |
| G5 | Full-run evaluator has 500 unique case verdicts on Evidence/Reasoning/Decision; sample verdicts and interview defense are reviewed |
| G6 | Full output passes checker/evaluator; manifest, traces and usage report reconcile to the same run and hash; rerun is byte-identical |
| G7 | Exact-file package review, clean-room proof and secrets scan; participant confirms files before upload; finalization remains a separate confirmation |

Routine gates are delegated to the main agent only under the participant’s dated deadline exception and only on executed evidence. Any red gate requires explicit waiver; starred Phase 0R decisions, packaging/valid-checkpoint upload, final upload, finalization, and participant decisions remain confirmed by the participant. The checkpoint-grade proof is G4 plus clean-room subprocess proof of main/checker/evaluator, established early; it does not authorize upload or replace the G6 candidate package.

## Test portfolio

Use stdlib `unittest` for the shipped clean-room path. Keep pytest as a developer convenience only. Test normal cases, edge values, null/future/pending records, one and multiple limit rows, objective-specific ordering, ties, zero outcomes, peer scopes, A/B assignment mismatch, multi-arm comparisons, creative-asset mismatch, and shared caps. Build interaction fixtures from the census rather than relying on the sample wording. Every test should assert an externally meaningful result, not merely that a function ran.

The checker is independent of planner internals. It validates the serialized artifact and cross-checks cited IDs against evidence actually read. Teeth tests intentionally mutate one contract property at a time and expect a specific rejection. Checker-code mutants may help development but are not a gate. Resume/cache logic is not added unless measurement shows runtime, crash, or baseline benefit.

## Production trace

The per-case record should make decisions inspectable without rerunning the whole process: normalized inputs, trigger features, branch, tool/query names, read/cited IDs, derived metric inputs, gate statuses, excluded-candidate reasons, cap arithmetic, allocation and unallocated budget, exception/warning, and operation counts. The run manifest should identify deterministic inputs/config/version and hashes; timestamps can be informational but must not change decision ordering or output bytes.

## Model and usage policy

No provider key exists for the current submission. Therefore the scored run makes zero model requests and reports zero model tokens/cost. Do not fake a token count. If a future advisory seam is enabled after measurement, it needs an enum/schema contract, fact/ID/number allow-list validation, content-hash cache, per-call cost logging, deterministic fallback, and explicit evidence that it improves the baseline. It never changes an allocation or checker verdict.

## Delivery and interview

The submission guide is authoritative for slots, limits, trace requirements, and packaging. Before packaging, inspect each exact file and the archive contents; scan for secrets; ensure the full-run evaluation and usage report refer to the same output; then ask for approval. Explain the agent as a pipeline of observe → retrieve → constrain → decide → verify, with every stage reflected in traces. In the interview, distinguish reported attribution from causal incrementality, explain abstentions and binding constraints, and identify what more data or an experiment would resolve. Do not claim a top rank is guaranteed.
