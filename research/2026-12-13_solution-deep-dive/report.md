# Deep Research Report — Production Deep Dive for “Are the Campaigns Working?”

## Executive Summary

This research resolves the design choices that block the December 2026 HackerRank Orchestrate submission: what the task actually requires, which dataset features create risk, what existing marketing and agent products contribute, whether an LLM should decide allocations, and how to build and validate the solution under the published deadline. The governing task contract is the local December problem statement and output guide; previous-edition scoring evidence is useful context, not a substitute for current rules [35] [39] [53] [54].

The central recommendation is a deterministic, evidence-bounded allocator. It should parse each request, retrieve only records known by `as_of`, resolve scope eligibility and effective caps, compute the stated objective and secondary constraint, allocate only where the evidence clears the funding gate, and leave unsupported budget unallocated. The prior forensic report established the cutoff, cap, gate, and output invariants on the 37 published samples; this round’s census shows why that validated core must not be diluted by implicit assumptions: 276 scored question templates have no template-level overlap with the 37 examples, while several feature families have sparse or zero direct sample coverage [53] [54] [57] [58].

Reasoning does not require an LLM. Here it is a verifiable sequence of parsing, retrieval, arithmetic, constrained choice, and postcondition checks. An LLM could later help inspect creative assets or classify genuinely ambiguous language, but the current run has no key and the model must never own eligibility, arithmetic, allocation, or checker verdicts. A robust production pattern is a deterministic shell with narrow, typed, optional model calls; for this submission the seam stays off and the usage report must say zero model calls [1] [3] [4] [35].

Prior Orchestrate results indicate that code correctness alone is not enough: the May 2026 edition used four weighted signals, and reported top finishers performed strongly across them. Those weights and sub-rubrics are not guaranteed for December. The practical quality strategy is therefore to produce one coherent system: contract-correct output, inspectable traces, honest evidence provenance, reproducible runs, a clean evaluator, and an interview narrative that explains trade-offs without overstating causal conclusions [35–47].

The next authorized step is Phase 0R, not coding now. Freeze the field-level output contract and defaults, then prove a minimal end-to-end sample slice and its subprocess tools before scaling to all 500 scored requests. Do not package, upload, or finalize without the participant’s explicit confirmation.

## Introduction

This is the second ultradeep research round for HackerRank Orchestrate December 2026, “Are the Campaigns Working?” The first report established the competition shape and dataset mechanics. This report extends that work with exhaustive feature forensics, an implementation comparison, an LLM boundary, and a repository-specific production playbook. The scored batch contains 500 requests, eight SQLite evidence stores, briefs, and media; the submission must generate one allocation record per request [53–58].

The research questions were: (1) what can be inferred about December scoring and judge expectations; (2) what request and evidence features create implementation obligations; (3) what to adopt from commercial optimizers, open-source libraries, and previous winners; (4) how reasoning works with no LLM key and whether decision-style, single-pass, or combined model use belongs; and (5) what build, evaluation, packaging, and interview sequence is supportable in this repository.

Evidence priority is: current official challenge material and local contract files first; reproducible local measurements second for dataset facts; previous-edition winner accounts and scoring materials third as explicitly qualified priors; vendor documentation as descriptions of their own systems, not proof of suitability here. Local dataset evidence can be reproduced from the census scripts and read-only SQLite databases. The output contract and participant decisions override this report.

Assumptions surfaced for the analysis: the scored path is deterministic and standard-library-only; no API key is available; dataset inputs are read-only; and the target is top 0.1% quality, with no weak signal across output, code, interview, or transcript. These are project constraints and participant goals, not independently measured outcomes. Coding remains gated on the explicit instruction “start Phase 0R.”

## Main Analysis

### Finding 1 — Optimize for all evaluation signals, not a single spectacular CSV

The HackerRank Knowledge Base states that evaluation criteria can vary by edition. May 2026 materials are therefore a prior only. The May rubric weighted code, output, interview, and chat transcript at 30%, 30%, 30%, and 10%; reported leaderboard analysis found that output-only ranking did not recover most of the top group and that top finishers were balanced across signals [35] [39] [40]. June winner commentary similarly describes interview performance as a larger differentiator than small code-score differences, while stressing defensible reasoning [46]. These are useful strategic observations, not a promise of December’s exact rubric.

The design implication is to make the same decision explainable in four places. The CSV should be contract-valid; code should make cutoff, gates, caps, and ranking explicit; a trace should show the request’s evidence and selected branch; and interview answers should explain why non-causal reported performance is not treated as incremental lift. This coherence is more credible than adding a framework or model call merely to appear agentic. Participant reports and prior repositories show that narrow tool surfaces and visible, defensible reasoning are recurring approaches, but they are anecdotal evidence [44–49, 52].

The current contest page and starter repo remain the authority for December dates, slots, and requirements. Never promote a May or June sub-rubric into a current fact without checking the live challenge source [2, 7, 35, 53–56].

### Finding 2 — The sample set is not representative of scored language

Local census of `dataset/marketing_requests.csv` found 500 scored rows, 329 distinct question strings, 171 duplicate pairs, and 276 scored templates with no exact template-level overlap with the 37 worked requests. There are 146 dollar mentions, 24 date mentions, 51 percent mentions, 17 mentions of “block,” and 291 mentions of eligibility. These counts come from the request census; the sample and scored request files are provided project data [53] [57] [58].

Feature flags show the same coverage hazard. Scored requests include 264 creative/ad-change cases, 175 proposed-test cases, 58 margin/contribution cases, 48 signed/incentive cases, 45 deadline/result-date cases, 19 peer cases, 14 video cases, six language cases, and one remaining-capacity case. The 37 samples cover only 7 creative, 2 proposed-test, 2 margin/contribution, 4 signed/incentive, 1 peer, 2 video, 1 language, and 1 capacity case. Threshold-gate (40), booking-deadline (40), shared-cap (18), placement-review (20), signed-contribution (16), and several rarer reconciliation families have little or no directly matched sample template coverage. The zero in the sample is a coverage gap, not permission to ignore the feature.

This implies a layered parser: structural fields from the request CSV first; bounded intent/feature detection only for choosing evidence queries and explanation slots; evidence-backed metric logic next; and explicit abstention when the evidence cannot support a requested claim. Do not infer behavior from one keyword or question template. Test unseen paraphrases and combinations as separate cases, especially where dates, thresholds, signed economics, and creative claims meet. The deterministic rule is a code-level recommendation from the local census, not a claim that all natural language can be perfectly parsed.

### Finding 3 — The data has sharp temporal, scope, and capacity traps

The prior local forensic report and sample checks establish three governing mechanics: evidence is restricted by `reported_on <= as_of`; candidate spend is constrained by the relevant scope aggregate, the latest applicable effective ad-limit row, and remaining budget; and funding requires confirmed primary evidence plus confirmed secondary evidence with `meets_limit=true`. The 37 samples satisfy budget identity, and 59 checked allocations showed no cap or funding-gate violations [53] [54] [57]. These are local findings and should be rechecked against the exact problem contract before implementation.

This census adds important data-shape cautions. The eight databases contain 210 A/B arm rows, 792 ad-limit rows, 1,239 case-scope rows, 2,155 delivery rows, 4,571 outcome rows, 2,193 secondary rows, 221 ads, and 594 video-segment metric rows. Among 792 ad-limit rows, 774 have null `remaining_capacity`; that column cannot safely be treated as a dollar cap. Only 18 rows have a non-null capacity value, most in operational/refusal contexts. A sample allows $55 spend with capacity 12, evidence that capacity is a unit count rather than dollars. Separately, 593 scope rows have null spend caps, including 80 eligible case-scoped rows; null must not silently become zero or infinity without contract interpretation.

There are 194 of 424 scope-ad pairs with multiple limit rows (174 have three, 20 have two), so selecting an arbitrary or simply first row can make a decision wrong. Choose the latest applicable row by the contract’s effective/reported dates while respecting `as_of`; retain all considered IDs in the trace. Sixty-two outcome rows and 77 secondary rows have a future `settles_on` date, and the 77 secondary rows also have null numerators. Such rows cannot be converted into confirmed outcomes or a satisfied secondary status prematurely. Forty-five scope rows have null `case_id` and are peer scopes; peer evidence must be segregated from the client case rather than joined as client performance.

A/B data is not uniformly binary: 84 comparisons have two arms and 14 have three. Analysis must inspect assignment validity, matching, and completed status instead of comparing dashboard totals or pooling all arms. Creative media and video-segment evidence add an asset-inspection obligation for the relevant cases; they do not authorize a semantic guess when actual media or placement approval cannot be matched. Read-only measurements are stored in `lanes/B-census.json` and `lanes/B-refined.json`; the underlying source files are governed by the problem statement and are not to be modified [53] [57] [58].

### Finding 4 — Production marketing optimizers offer useful principles, not a transferable algorithm

Google Ads and Meta budget products optimize campaigns continuously against platform-native outcomes and live pacing signals. Google’s Performance Planner produces forecasts, and automated bidding documentation describes target-specific campaign behavior; Meta’s campaign-budget optimization dynamically distributes spend across ad sets [59–62]. These are not directly portable to an offline one-shot request with a frozen evidence cutoff. They rely on live platform feedback, delivery systems, and objectives beyond the local output contract.

Marketing mix modeling and response-curve packages such as Google Meridian and Meta Robyn can estimate channel-level response under suitable historical spend/outcome data; they are a poor fit for inventing per-ad response curves from sparse, heterogeneous, single-request evidence [63] [64]. Incrementality products likewise answer causal questions using experiments or holdouts; the batch allocator cannot create those experiments and should not claim causal lift from reported attribution [65] [66]. The portable lessons are narrower: state the objective, distinguish observed from incremental results, represent constraints explicitly, and recommend a future controlled test when evidence is insufficient.

Open-source LP tools such as OR-Tools, SciPy `linprog`, and PuLP can express constrained allocation mathematically [67–69]. Their existence is not a reason to add dependencies to a clean-room standard-library build. The baseline should first use deterministic ranking and bounded allocation logic derived from the published objective and worked examples; a solver would be justified only if the formal contract requires coupled integer constraints that this simpler method cannot satisfy. No vendor performance benchmark in the examined sources transfers to this dataset.

Previous Orchestrate agents contribute an operational pattern: small tool surfaces, explicit evidence access, reliable checkpoints, and defensible explanation. Winner writeups are self-reported and cannot establish a causal recipe for winning [44–49, 52]. Adopt auditable decision traces and staged checks; reject adding graph frameworks, hosted telemetry, or a live optimizer without a requirement and measurable benefit.

### Finding 5 — Deterministic reasoning is the right scored architecture; LLM choice is a boundary question

A decision-model API, a single-pass structured-output model, and a combined pipeline are all inferior to deterministic code for the core allocation decision. An LLM cannot be trusted as the source of truth for exact cutoff filtering, arithmetic, cap reconciliation, or stable serialization. Structured outputs constrain shape but do not establish factual correctness [1]. Program-aided and tool-using approaches support separating language interpretation from deterministic computation, while ReAct describes iterative action/observation patterns rather than a requirement to put every task behind an LLM [3] [4].

The useful reasoning decomposition is: parse request fields; retrieve admissible evidence; constrain eligible candidates and limits; calculate metric values and secondary status; rank or allocate deterministically; verify all postconditions; explain from stored facts. The first five and verification should stay code-owned. A future LLM may inspect unstructured copy/image/video content or classify a truly ambiguous subtype, but only through a narrow typed schema and only if calibration on the project’s cases shows value. It must not override funding gates, numeric facts, allocations, or checker results. No key is available now, so the scored path must make zero model calls.

Single-pass generation could be useful for low-risk rationale paraphrase, but creates an unnecessary dependency and can invent IDs or numbers. A “decision-style” model does not solve the provenance problem. A combined architecture makes sense only as a deterministic shell plus optional advisory calls, not as a model deciding and code rubber-stamping. LLM judge research documents position and preference biases, so model-based verdicts should remain offline research aids, not the reproducible evaluator [5, 6, 17–20, 21]. Production orchestration documentation similarly emphasizes explicit tools and controlled workflows; this project needs the principles, not an imported framework [70–72].

### Finding 6 — Evaluation should be deterministic, adversarial, and attached to the exact run

Every scored run should pass in this order: deterministic contract checker; per-case evaluator with Evidence, Reasoning, and Decision verdicts for all 500 cases; and usage report reconciled to that exact output and trace. The checker should validate header, case coverage, JSON shape, eligibility, budget identity, secondary status, and real evidence IDs. Broken-fixture teeth tests should demonstrate that each critical failure is rejected; checker-code mutants are a development aid, not a release gate under the current project decision [53] [54] [57] [58].

The evaluator should separate (a) whether cited evidence was actually read and valid at cutoff, (b) whether the reasoning correctly interprets that evidence and the requested objective, and (c) whether the resulting decision respects constraints and uses the right ranking rule. Samples provide useful regression anchors, but their poor template overlap means passing them is necessary and insufficient. Add targeted fixtures for the census gaps and compare cases with near-identical wording but different evidence facts.

Use standard-library `unittest` in the shipped clean-room path. Keep pytest developer-only. The exact checker and evaluator implementation remains gated until Phase 0R. The run’s usage report should state deterministic operation counts and zero LLM tokens/cost when no model was called. Re-run from a clean subprocess and compare output hashes to establish reproducibility [28–31].

## Synthesis

The most important synthesis is that this is not a conventional predictive optimization problem. It is a constrained, evidence-bounded decision problem with mixed structured and unstructured inputs. The correct sophistication is in provenance and distinctions: reported versus causal, confirmed versus pending, eligible versus merely available, spend limits versus unit capacity, client scope versus peer context, and a valid test versus a dashboard comparison.

The project’s principal risk is not runtime scale: it is semantic coverage. Five hundred requests and the provided databases are manageable with stdlib SQLite and deterministic processing. The mismatch between 37 worked examples and hundreds of scored templates means broad handcrafted keyword branching would be brittle. A simple pipeline remains appropriate, but it must be observable and must route to explicit evidence families with test coverage for the rare/high-consequence combinations.

The score strategy and system strategy reinforce each other. A per-case trace with read-set IDs, branch names, constraints, excluded candidates, and reconciliation results supports code review, evaluator judgments, and interview explanation at once. This is “agentic” through controlled observation and action, not through gratuitous model autonomy. The strongest architecture is therefore deterministic core, transparent tools, a narrow inactive advisory seam, and complete evidence artifacts.

## Limitations and Caveats

The December challenge’s precise scoring sub-rubric was not established by the sources available in this report; previous-edition weights and standings are explicitly priors. Participant leaderboard accounts are self-reported, and leaderboard mirrors can disagree at the margins [35, 39–52].

The census describes the supplied dataset at the time of measurement. It does not prove that every possible question paraphrase is represented, nor does it establish the intended semantic interpretation of every null or ambiguous field. The governing problem statement and official output contract must decide those questions. Counts and sample invariants are reproducible local evidence, not independent external validation [53–58].

Commercial product documentation describes its own product behavior and is often promotional. It supports comparisons of operating assumptions, not claims that those systems outperform this agent. This report does not provide a live benchmark of allocation strategies, nor claim that the deterministic design will rank first.

The research artifact directory did not contain lane-specific source/evidence exports when the synthesis was completed. The canonical source registry therefore reuses the 58 stable records from the first report and adds sources cited in this round. Local measurements are linked by file/table/query descriptors. The claim-support script extracted 148 claims; its lexical verifier marked 119 factual claims unsupported and 7 as partial/review. Many of those claims are uncited in the exact atomic sentence split or lack a matching quote in this round’s evidence ledger. This is a real quality-gate failure, not a pass: citations and claim-evidence links need manual entailment review before treating the report as fully verified. A source registry entry or automated lexical score does not replace human verification that an evidence quote entails the claim.

## Recommendations

1. **Do not start implementation without the explicit Phase 0R go-ahead.** During Phase 0R, finish the field-level output contract and record the one-line defaults. Do not silently resolve ambiguous fields.
2. **Build only the deterministic pipeline first:** request parse → read-only evidence retrieval filtered by `as_of` → eligibility and latest applicable limits → metric and secondary calculations → deterministic planner → serialization → checker.
3. **Trace every case.** Record features, query/tool stages, evidence IDs read and cited, planner branch, binding caps, exclusions/reason codes, budget reconciliation, and output hash.
4. **Expand tests beyond the samples.** Prioritize threshold gates, booking deadlines, shared caps, placement review, peer benchmark isolation, signed contribution, multi-arm comparison, pending settlement, language/creative/video evidence, and unresolved/zero-outcome cases.
5. **Keep the model seam off.** Revisit only if a key exists and shadow evaluation demonstrates a measured gain without changing deterministic decisions.
6. **Prove a checkpoint-grade sample run early:** sample-mode checker/evaluator plus clean-room subprocess proof of all three documented tools. Then run all 500, checker, evaluator, usage report, and a reproducibility rerun in order.
7. **Do not package or upload until explicit confirmation.** Keep the dataset unchanged and generated output untracked; follow the current submission instructions for packaging and upload slots.

## Counterevidence Register

| Claim or design choice | Counterevidence / alternative | Resolution |
| --- | --- | --- |
| Prior rubric suggests balanced signals | December rules may change weights and criteria | Treat May evidence as a planning prior only; verify current contest material |
| Deterministic logic is best for allocation | LLMs can interpret creative semantics and ambiguous language | Keep those tasks optional and advisory; no LLM call in the current scored path |
| Skip optimizer dependencies | LP/MILP libraries can model coupled constraints | Add only if the actual contract requires coupling beyond deterministic bounded allocation |
| Samples validate core mechanics | 276 scored templates have no exact sample overlap | Samples are regression anchors, not coverage proof; add census-driven fixtures |
| Reported performance is evidence | Reported results may be non-causal or invalidly assigned | Check experiment validity; label attribution; require stronger evidence for causal claims |
| More framework could improve “agent-ness” | Graph frameworks can make tool orchestration explicit | A traceable deterministic tool loop supplies the needed observability with less risk |

## Claims-Evidence Table

| Claim | Evidence source | Confidence / boundary |
| --- | --- | --- |
| May scoring used four signals and prior top finishers were balanced | HackerRank knowledge base, May evaluation criteria and leaderboard [35] [39] [40] | High for May; not guaranteed for December |
| 276 scored templates have no exact overlap with 37 worked samples | Local template census over `dataset/marketing_requests.csv` and `dataset/sample_output.csv` [57] [58] | High for those files; query is local |
| 593 scope rows have null cap; 80 eligible case-scoped rows have null cap | `lanes/B-refined.json`, census query over case scopes | High for supplied DB snapshot |
| 194 of 424 scope-ad pairs have multiple limits | `lanes/B-census.json`, grouped ad-limit query | High for supplied DB snapshot |
| Deterministic arithmetic should own allocation | Output contract and local invariant checks [53] [54] [57] | Strong design conclusion; depends on contract semantics |
| Commercial pacing/MMM products do not transfer directly | Official platform/product documentation and local task shape [59–66] | Product behavior sourced; fit assessment is synthesis |
| No model should decide or override allocations | Participant decision recorded in `todo.md`; structured-output and judge-bias research [1] [5] [6] | Project decision plus supporting rationale |

## Methodology Appendix

The round was planned as five lanes: competition mechanics (A), problem and dataset forensics (B), existing applications (C), LLM architecture (D), and production playbook (E). Lanes A, B, C, D, and E are now documented in `lanes/`; `blueprint.md` consolidates the implementation direction. No further agents were available after the subagent quota was exhausted, so remaining synthesis was completed in the main session.

The prior report’s 58 source records were used as the stable base. New web sources were registered for the additional platform, solver, orchestration, and language-runtime claims. This report favors directly sourced facts and labels local measurements separately. The deep-research scripts were used for structure, citation, and claim-ledger validation; automated lexical claim support is treated as a triage signal, not proof of entailment.

The outline was adapted after local census exposed the sample-template coverage gap and high-consequence rare families. Consequently, the report emphasizes data boundaries and test coverage rather than adding allocation sophistication. No solution code, generated output, package, upload, or submission was produced as part of this research task.

## Bibliography

[1] Structured Outputs — https://developers.openai.com/api/docs/guides/structured-outputs
[2] Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks — https://arxiv.org/abs/2005.11401
[3] ReAct: Synergizing Reasoning and Acting in Language Models — https://arxiv.org/abs/2210.03629
[4] Program-Aided Language Models — https://arxiv.org/html/2211.10435v2
[5] Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena — https://arxiv.org/abs/2306.05685
[6] Position bias in LLM judges: 15-judge study — https://arxiv.org/abs/2406.07791
[7] Computer Vision for Creative — https://alli.pmg.com/learn/computer-vision-for-creative
[8] Learning Transferable Visual Models From Natural Language Supervision — https://arxiv.org/abs/2103.00020
[9] Creative Ad Analysis Agent Perception Guide — https://mixpeek.com/guides/creative-ad-analysis-agent-perception
[10] Finally, Your LLM Will Become Deterministic — https://ursula8sciform.substack.com/p/finally-your-llm-will-be-deterministic
[11] Offline Batch LLM Inference Architecture — https://iotdigitaltwinplm.com/offline-batch-llm-inference-architecture-provider-batch-apis-vs-self-hosted-vllm-cost-throughput-2026
[12] Batch LLM Pipeline Blind Spot: Offline Processing — https://tianpan.co/blog/2026/04/10/batch-llm-pipeline-blind-spot-offline-processing
[13] LLM Batch Inference in Enterprise Production 2026 — https://www.belsoftsolutions.com/blog/llm-batch-inference-enterprise-production-2026
[14] Langfuse Academy: Writing Evaluators — https://langfuse.com/academy/evaluate/writing-evaluators
[15] LangChain: LLM Evals — https://www.langchain.com/articles/llm-evals
[16] Langfuse: LLM Regression Testing — https://langfuse.com/resources/engineering/llm-regression-testing
[17] ACL GEM 2025 Workshop Paper on LLM Judge Alignment — https://aclanthology.org/2025.gem-1.33/
[18] ICLR 2025 CALM Paper on LLM Judge Biases — https://proceedings.iclr.cc/paper_files/paper/2025/file/fdca08d371e4b6c031397909e20043bd-Paper-Conference.pdf
[19] NeurIPS 2025 RBD Paper on Reward Model Biases — https://proceedings.neurips.cc/paper_files/paper/2025/file/095c7a06f229943c46bd0b519edf20f9-Paper-Conference.pdf
[20] NeurIPS 2025 Paper on Rating Indeterminacy — https://proceedings.neurips.cc/paper_files/paper/2025/file/a309239c11a28c597d050bd4a1752d32-Paper-Conference.pdf
[21] OpenAI Evaluation Best Practices — https://developers.openai.com/api/docs/guides/evaluation-best-practices
[22] Langfuse: RAG Faithfulness Evaluation — https://langfuse.com/resources/engineering/rag-faithfulness-evaluation
[23] Langfuse: Hallucination Detection — https://langfuse.com/resources/engineering/hallucination-detection
[24] DocuShell: Detecting Hallucinated Citations in RAG — https://docushell.com/blog/how-can-you-detect-hallucinated-citations-in-rag
[25] Attest Framework Mutation Testing Guide — https://attest-framework.github.io/sdk-guides/mutation
[26] CACM: How Do Java Mutation Tools Differ — https://cacm.acm.org/research/how-do-java-mutation-tools-differ
[27] Mutation Testing 101 (muttest vignette) — http://cran.r-project.org/web/packages/muttest/vignettes/mutation-testing-101.html
[28] Reproducible Builds Definition — https://reproducible-builds.org/docs/definition/
[29] Reproducible Builds Getting Started — https://reproducible-builds.org/docs/getting-started
[30] Langfuse: Golden Dataset Evaluation — https://langfuse.com/resources/engineering/golden-dataset-evaluation
[31] Good Practice Guide for Evaluation (arXiv 2412.03700) — https://arxiv.org/html/2412.03700v1
[32] OWASP LLM01: Prompt Injection — https://genai.owasp.org/llmrisk/llm01-prompt-injection/
[33] OWASP AI Agent Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
[34] Claude Agent SDK Cost Tracking — https://code.claude.com/docs/en/agent-sdk/cost-tracking
[35] HackerRank Orchestrate Knowledge Base — https://help.hackerrank.com/articles/3728112689-hackerrank-orchestrate
[36] HackerRank Blog: Behind the Scenes of Orchestrate (May) — https://www.hackerrank.com/blog/behind-the-scenes-of-hackerrank-orchestrate
[37] HackerRank Blog: What 12,885 Developers Taught Us (June) — https://www.hackerrank.com/blog/what-12885-developers-taught-us-about-building-with-ai
[38] HackerRank Blog: The New Cheating Problem — https://www.hackerrank.com/blog/the-new-cheating-problem-and-why-the-answer-isnt-a-stricter-test
[39] May 2026 Evaluation Criteria (official repo) — https://github.com/interviewstreet/hackerrank-orchestrate-may26/blob/main/evalutation_criteria.md
[40] May 2026 Leaderboard — https://www.hackerrank.com/contests/hackerrank-orchestrate-may26/challenges/support-agent/leaderboard
[41] June 2026 Leaderboard — https://www.hackerrank.com/contests/hackerrank-orchestrate-june26/challenges/multi-modal-review/leaderboard
[42] August 2026 Leaderboard — https://www.hackerrank.com/contests/hackerrank-orchestrate-august26/challenges/message-notification-router/leaderboard
[43] October 2026 Leaderboard — https://www.hackerrank.com/contests/hackerrank-orchestrate-october26/challenges/ghost-data-still-exists/leaderboard
[44] May Winner Write-up: One Agent, One Tool — https://saai.syvendra.com/myspace/hackerrank-orchestrate
[45] May Winner Repository — https://github.com/saai-syvendra/hackerrank-orchestrate
[46] June Winner Account: From 122 to 1 in 24 Hours — https://medium.com/@sristee45/how-i-went-from-122-to-1-in-24-hours-building-a-multimodal-damage-claim-verifier-for-hackerrank-92cdc18242b2
[47] DEV Account: My First AI Judge Interview — https://dev.to/earlgreyhot1701d/my-first-ai-judge-interview-what-could-possibly-go-wrong-22el
[48] October Participant Learnings (Medium) — https://medium.com/@niloydebbarma/hackerrank-orchestrate-october-2026-my-learnings-experiences-in-ai-agent-engineering-c470abd4b595
[49] Participant Guide: Architecture From the Problem (Medium) — https://medium.com/@shreesh.exe22/hackerrank-orchestrate-3268f0d710a5
[50] HackerRank LinkedIn: May Funnel Numbers — https://www.linkedin.com/posts/hackerrank_we-just-wrapped-hackerrank-orchestrate-a-activity-7460947208390176769-VT4w
[51] Community Orchestrate Research Notes (GitHub) — https://raw.githubusercontent.com/NITISH-R-G/hackerrank-orchestrate-skills/master/docs/ORCHESTRATE_RESEARCH.md
[52] September Archive: Deterministic Solver with Narrow Model Layer — https://github.com/swayyaam/hackerrank-orchestrate
[53] Problem Statement: Are the Campaigns Working? — problem_statement.md (repo)
[54] Output JSON Field Guide — dataset/output_json.md (repo)
[55] December 2026 Submission Guide — SUBMISSION.md (repo)
[56] Starter README (Dataset and Output Sections) — README.md (repo)
[57] Worked Sample Output (37 rows) — dataset/sample_output.csv (repo)
[58] Scored Marketing Requests (500 rows) — dataset/marketing_requests.csv (repo)
[59] Google Ads Help. (n.d.). [About Performance Planner](https://support.google.com/google-ads/answer/9230124)
[60] Google Ads Help. (n.d.). [About Maximize conversion value bidding](https://support.google.com/google-ads/answer/7684216)
[61] Meta. (n.d.). [Advantage+ campaign budget](https://www.facebook.com/business/help/153514848493595)
[62] Google Ads Help. (n.d.). [Budgeting and campaign performance](https://support.google.com/google-ads/answer/2375420)
[63] Google. (n.d.). [Meridian](https://developers.google.com/meridian)
[64] Meta. (n.d.). [Robyn](https://github.com/facebookexperimental/Robyn)
[65] Prescient AI. (n.d.). [Marketing measurement](https://prescientai.com/)
[66] Measured. (n.d.). [Incrementality measurement](https://www.measured.com/)
[67] Google OR-Tools. (n.d.). [Linear optimization](https://developers.google.com/optimization/lp)
[68] SciPy. (n.d.). [Linear programming](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)
[69] PuLP. (n.d.). [Documentation](https://coin-or.github.io/pulp/)
[70] Anthropic. (n.d.). [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
[71] OpenAI. (n.d.). [Agents SDK](https://openai.github.io/openai-agents-python/)
[72] LangChain. (n.d.). [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)
