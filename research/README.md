# Research

Deep-research artifacts for the December 2026 Orchestrate challenge.
Start with the main report; the JSONL files are its evidence persistence
(skill format: stable source IDs, evidence rows, claim ledger, run manifest).

## 2026-12-13_campaigns-agent (ultradeep, 5 parallel lanes)

| File | What it is |
| --- | --- |
| `2026-12-13_campaigns-agent/report.md` | **Main report.** Competition/scoring, dataset forensics (proven cutoff/caps/subtypes), decision architecture verdict (deterministic backbone, judge advisory-only, LLM-ready interfaces off), evaluator science, existing-app audit, and the production build plan (Phase 0R–8R) with gates. |
| `2026-12-13_campaigns-agent/sources.jsonl` | 58 registered sources with stable sha256 IDs (display numbers [1]–[58] in the report bibliography). |
| `2026-12-13_campaigns-agent/evidence.jsonl` | 55 evidence rows (quotes/paraphrases/data points with locators). |
| `2026-12-13_campaigns-agent/claims.jsonl` | 171 extracted claims linked to cited sources/evidence; verification: 0 factual unsupported (22 supported, 67 partial, 82 needs-review by lexical heuristic). |
| `2026-12-13_campaigns-agent/run_manifest.json` | Run query/mode/timestamps, surfaced assumptions, provider config, artifact paths. |

**Validator results:** `validate_report.py` ALL CHECKS PASSED ·
`verify_citations.py` 49/58 URL-verified (6 local repo sources flagged
suspicious by design, 3 HTTP 403/404 secondary sources retained with
triangulation) · `verify_claim_support.py` 0 factual unsupported.

**Headline decisions fed into `todo.md`:** deterministic-first agent (no API
key), Phase 0R spec freeze before coding (allocation/cutoff/metric/entrypoint/
trace/manifest/evaluator design), byte-identical clean-room rerun, scripted
packaging, two-pass transcript, absolute UTC timeline (candidate 09:30 UTC,
finalize 11:00 UTC, interview complete by 13:30 UTC).
