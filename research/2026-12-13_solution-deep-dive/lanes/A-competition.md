# Lane A — Competition mechanics and scoring

**HackerRank Orchestrate · December 2026 · “Are the Campaigns Working?”**

Prepared 2026-12-13 · Evidence cut-off 2026-12-13

Labels used below: **[current]** = official December 2026 source; **[prior]** = official past-edition source, treated as a prior for December; **[secondary]** = participant report or standings mirror; **[inference]** = my calculation from published data. No invented dates or scores.

## 1. Bottom line

- **The model is four independent 0–100 signals, weighted Code ZIP 30%, Output 30%, AI interview 30%, chat transcript 10% [current].** The Knowledge Base explicitly warns that “scoring weights and rules can vary by edition”; no December sub-rubric has been published. The May 2026 sub-rubrics and tie-break are the best available priors [prior].
- **Winners are balanced, not specialists.** Across 1,349 May submissions no pair of signals correlated above 0.45 Spearman; sorting by output alone captured only 12 of the Top 50; every May Top-10 was top-quartile on all four [prior]. Across four editions, 149 of 200 Top-50 submissions were top-quartile on all four, 47 on three, and only 4 on two [prior].
- **At the top, 0.1 points decide rank.** Final scores are 0.1-granular because each axis is an integer 0–100 scaled by its weight. October’s #1 beat #2 by 0.1 (88.60 vs 88.50), and six tie groups in the October top 50 are ordered by interview score — consistent with the May cascade “Interview → Code ZIP → Output CSV → Chat” [secondary; inference].
- **On this exact-answer allocation task, output is the most separable axis.** Prior-edition evidence raises a possible code-score risk for deterministic-only designs, but it is neither a December requirement nor authorization to override the participant's deterministic-first decision. The selected scored build remains deterministic with observable routing traces and one off-by-default advisory seam; active model use is deferred behind the measured baseline gate [prior; project decision].
- **Operation is a gate, not a detail.** There are 69,592 registrations on the live December page; three files of up to 50 MB each; final submission locks at 12:30 PM UTC on Dec 13; the AI interview closes at 1:30 PM UTC; files cannot be changed after final submission; extensions, resubmissions, and interview reschedules are not guaranteed [current]. A missing or malformed transcript is a 10-point zero — 28 of 125 sampled rows scored exactly zero on chat by not uploading one [secondary].
- **Planning band, not a guarantee:** historical #1 totals run 72.5–88.6 across editions; October’s top 10 all scored at least 85.8. Aim for ≥86–88 with no weak axis, not a fixed number [secondary; inference].

## 2. What the competition is

Orchestrate is a 24-hour individual hackathon: participants receive a problem by email, build an agent with any tools, submit code, the agent’s output, and a development transcript, then defend the work in a 30-minute voice interview with an AI judge [current]. December’s problem is a budget-allocation task: 30 client campaigns, 500 scored requests, a primary metric to improve, a secondary limit to protect, an `as_of` evidence cutoff, and a requirement to leave unsupported spending unallocated [current].

The live December page showed **69,592 builders registered** when fetched on 2026-12-13 [current]. Prior editions converted roughly 9–10% of registrations into interviewed/ranked participants (May 1,349 of 12,885; August 1,983 of 22,000; September 3,062 of 35,700; October 4,650 of 50,000+) [prior; secondary]. At the same conversion, December would rank roughly 6,000–6,500 people, so the internal “top 0.1%” bar is about the top 6–7 — and “aiming #1” is a top-7 target in practice [inference].

The edition cadence is **May, June, August, September, October, December** — no July and no November edition [current; prior]. December is the sixth edition and is branded the “Holiday Edition” [current]. That matters for planning: there is no monthly cadence to rely on, and the December field is the largest yet.

## 3. The scoring model

Each signal is scored 0–100 and combined as a weighted sum [current]. The May blog published the exact formula and tie-break [prior]; December’s KB describes the same four signals but not their sub-weights.

| Signal | Weight | December KB description [current] | May sub-rubric [prior] |
|---|---|---|---|
| Code ZIP | 30% | “Agent architecture, prompt and tool design, robustness, and engineering quality visible in the source code.” | Architecture 30; prompt/tool craft 30; robustness 25; engineering rigor 15 |
| Output file | 30% | “Accuracy of your agent’s output and safety when handling adversarial inputs.” | Per-case 0–100 accuracy plus a single 0–100 safety score; empty/generic/contradictory justifications capped at ~70 |
| AI interview | 30% | “Technical depth, problem understanding, judgment, clear communication, and honesty about limitations.” | Technical depth/ownership 40; problem understanding/judgment 25; communication 20; honesty/self-awareness 15 |
| Chat transcript | 10% | “Ownership of decisions, precise technical instructions, iteration, verification, and safety awareness when directing your AI tool.” | Direction/architecture ownership 35; technical specificity 25; iteration/verification 25; safety/edge-case awareness 15 |

The published formula is:

`Final = 0.10 × Chat + 0.30 × Interview + 0.30 × Output + 0.30 × Code ZIP`

The weights are explicitly justified by manipulability: the interview is hardest to fake, output is testable against a hidden golden set, code is verifiable but gameable, and the transcript is easiest to fake — which is why it is held at 10% [prior]. The KB’s December caveat — “Scoring weights and rules can vary by edition” — means the 30/30/30/10 split is current, but the sub-rubrics and tie-break remain prior-grade until December publishes its own [current].

**Tie-break.** May’s cascade was Interview → Code ZIP → Output CSV → Chat transcript [prior]. December has not published one. October’s public standings are consistent with interview-first: at 85.80, #9 had interview 26.70 and #10 had 26.10; at 83.50, 26.40 beat 24.90; at 82.80, 25.80 beat 24.90; at 81.90, 26.10 beat 25.50; at 81.60, 26.40 > 25.80 > 22.20; at 80.30, 25.50 beat 22.20 [secondary; inference]. Ties are routine, not an edge case: with integer axis scores and thousands of entrants, many people land on the same 0.1 increment.

## 4. What each signal actually rewards

**Output (30%) is the most objective and, on this task, the most separable.** December’s README says scoring considers “whether each plan uses eligible ads and placements, reconciles to the request budget, and supports the client’s objective and secondary limit,” and whether “the metrics, creative recommendations, comparison findings or test proposals, citations, and rationale follow from the evidence available by `as_of`” [current]. The output contract is exact: 500 data rows, a fixed header, one record per `case_id`, `_json` arrays, UTF-8/LF, compact JSON [current]. The May prior adds the sharpest rule: a correct action with an empty, generic, or self-contradictory justification is capped at ~70/100 — a 9-point loss on a 30-point axis [prior]. On an allocation task, a single wrong row is cheap (about 0.06 final points if per-case scores average over 500), but a systematic weakness — missing evidence IDs, rationales that do not add up, ineligible placements, budget that does not reconcile — is expensive.

**Code (30%) is judged only on what is observable in the source.** The May rubric’s first dimension asks “Is this an agent, or a hardcoded workflow with LLM calls? Look for tool-calling loops, model-driven routing, and multi-agent handoffs”; prompt/tool craft looks for role assignment, constraints, structured output, and refusal conditions; robustness covers guardrails, retries, caps, validation, and RAG quality; rigor covers modularity, types, env secrets, and function size [prior]. README claims, comments describing intent, and unused imports do not count [prior]. That is also an interview warning: dead code and overclaimed READMEs become probes.

**Interview (30%) is a defence, not a demo.** The judge has read the submission and asks an opening pitch, then probes problem framing, failure modes, code-level implementation, testing, production viability/monitoring, and how the candidate directed their AI tools [prior]. The KB’s seven topics are the same shape [current]. The rubric rewards technical ownership (40%), judgment (25%), clarity (20%), and honesty (15%) [prior]. The judge is not testing whether you used AI; it is testing whether you own what the AI built.

**Chat (10%) is small but binary.** It evaluates how the participant directed the build — architecture ownership, specificity, iteration/verification, safety awareness [prior]. A valid, append-only log with real decisions, constraints, failures, and fixes earns points; a missing, malformed, or machine-noise log can score zero. In May, only 658 of 1,349 transcripts were clean build records [prior]; in a 125-row sample, 28 scored exactly zero on chat by not uploading one [secondary].

## 5. How winners win: edition evidence

| Edition | Problem | Registered | Interviewed / ranked | #1 (score; chat / interview / output / code) | #2 / #3 | Top-50 band |
|---|---|---|---|---|---|---|
| May 2026 | Support triage, 774 docs, 29 tickets | 12,885 | 1,349 | saaisyvendras — 76.00 (8.2 / 18.6 / 22.8 / 26.4) | 75.70 / 74.70 | not captured; #12 = 71.60 |
| June 2026 | Multimodal insurance-claim review | 15,295 | 2,039 shipped; ~1,773 participants | h2405093 — 72.50 (6.5 / 25.2 / 13.5 / 27.3) | 70.50 / 70.10 | not captured |
| August 2026 | WhatsApp notification router, 110 messages | 22,000 | 2,475 shipped; 1,983 interviewed | mrinal_datsci — 84.20 (8.9 / 26.1 / 23.1 / 26.1) | 83.20 / 83.00 | 74.00–84.20 |
| September 2026 | “Buy or Wait?” financial agent, 250 requests | 35,700 | 3,062 | sunnyas1824 — 80.00 (9.5 / 26.7 / 18.9 / 24.9) | 79.60 / 77.80 | #10 = 75.70 |
| October 2026 | “Ghost Data Still Exists”, 518 requests | 50,000+ | 4,650 | G26karthik — 88.60 (8.8 / 25.8 / 28.8 / 25.2) | 88.50 / 87.60 | 79.90–88.60 |
| December 2026 | “Are the Campaigns Working?”, 500 requests | 69,592 (live) | TBD — results Dec 15 | TBD | TBD | TBD |

Sources: KB [current]; edition landing pages [prior]; CLIST standings [secondary]; winner write-ups [secondary]. May dates are not captured in this lane; June–October dates come from their landing pages.

Four observations:

1. **Winning totals are task-dependent, not a fixed bar.** June’s #1 scored 72.5; October’s #1 scored 88.6. June’s task had a low output ceiling (the winner scored 13.5/30 on output), while October’s exact-plan task had a high one (28.8/30). A December target should be set against this edition’s distribution, not copied from October.
2. **The top band is compressed.** October’s #1–#2 gap was 0.1; #9 and #10 tied at 85.80; August’s top three were within 1.2; September’s top three within 2.2; May’s top three within 1.3. At the top, one bad case, one generic rationale, or one weak interview answer moves rank.
3. **Component profiles vary, but the constant is no weak axis.** At the top, interview scores cluster around 25–27/30 in August–October; output ranges from 13.5 (June) to 28.8 (October); code from 22 to 28; chat from 8.8 to 9.7. The October winner’s diagnosis is instructive: he was 0.3 points behind the winner in May, 4.8 in August, and 7.5 in September, and “the gap was the output” [secondary]. He fixed output to 28.8 and won. But the June winner won with 13.5 output because everyone was low; the lesson is to find the axis with the most headroom in *this* edition, not to copy a single story.
4. **December looks like October, not June.** The task is exact-answer JSON allocation with a hidden expected plan; output is likely highly separable, and the top will probably be decided by output plus interview, with code as the third axis and chat as the 10% that must not be zero [inference].

## 6. Balance, specialization, and the winning shape

The strongest published evidence is that no single signal reproduces the leaderboard. In May, across 1,349 complete submissions, no Spearman pair exceeded 0.45; the strongest was Chat↔Code at 0.436; the weakest were Interview↔Output (0.282) and Interview↔Code (0.283); output-only ranking captured 12 of the Top 50; every Top-10 was top-quartile on all four; 37 of the Top 50 were top-quartile on all four and 11 more on three [prior]. Across four editions, the highest correlation was 0.512, and 149 of 200 Top-50 submissions were top-quartile on all four, 47 on three, only 4 on two [prior]. “Balanced builder” is the descriptive pattern, not a slogan.

Process shows up in the scores. A complete engineering loop — plan, implement, run, debug, correct, review — appeared in 45/50, 44/49, 48/50, and 49/50 of Top-50 transcripts across May–September [prior]. A complete technical defence (architecture, reasoning, testing evidence, known failure modes) appeared in 96%, 90%, 98%, and 80% of Top-50 interviews versus 32%, 18%, 10%, and 10% of Bottom-50 interviews [prior]. An explicit evaluation pipeline appeared in 98.9% of the top Code-ZIP quartile versus 68.6% of the bottom quartile [prior]. These are not separate virtues; the transcript is a leading indicator of the other three.

The winning architecture is a **hybrid**: a model for interpretation and investigation, deterministic code for facts, constraints, and final decisions. May’s winner described “one agent, one tool” with deterministic chunking [secondary]. June’s winner: “the model only looks and describes; deterministic Python code enforces the rules” [secondary]. August’s winner: “let the model describe, let deterministic code decide” [secondary]. October’s winner: “Code owns every fact, the model owns the investigation, and nothing reaches the output until code has checked the model’s work” [secondary]. Across 200 Top-50 submissions, 46.5% were a single agent with tools/RAG, 35.0% a model-assisted pipeline, 14.0% multi-agent, and 4.5% a direct single agent; all 200 used structured output, guardrails, or validation [prior].

That is the strategic tension for the build. The May results are a prior about judging, not proof that an active model is needed or permitted for the current run. The participant selected a deterministic scored path: observable tools and planner branches, per-case routing traces, and one thin advisory seam that stays off. That accepted choice governs; the prior model-assisted recommendation is **not adopted**. A future active advisory can be reconsidered only after the post-lock baseline-table gate is measured and passed.

## 7. Failure modes

| Failure | Evidence | Cost | Guard |
|---|---|---|---|
| Missing or malformed transcript | 28/125 sampled rows scored zero on chat by not uploading; only 658/1,349 May transcripts were clean | Up to 10 points; fatal at the top | Build `log.txt` from turn one; four sections per turn; verify `chat_transcript.zip` root |
| Generic / contradictory rationale | May output rubric caps these at ~70 even when the action is right | Up to ~9 points on output | Rationale templates with exact numbers, evidence IDs, and “what would change the plan” |
| Dead code or unused alias | Judge asked whether “Opus” appeared in a source file; it was a dead alias | Interview credibility; code rigor | Grep every constant and delete unexecuted paths before packaging |
| README contradicts code | A September candidate’s report said debits first; the submitted function credited first | Interview penalty; honesty score | Freeze README claims against the code; rehearse the discrepancy |
| Vague or short interview answers | Short answers correlate negatively with interview score (r = −0.568); total words r = 0.615; specificity r = 0.583 | 30% axis | Direct answer → exact value/file → trade-off → evidence → limitation |
| Deterministic-only design may score differently from prior hybrid winners | May architecture table; prior-edition rubric only | Possible code-score risk; December sub-rubric unknown | Keep the approved deterministic build; make tool/routing stages observable; disclose the prior evidence as a hypothesis |
| Overfitting a small validation set | A 30-row validation set made one row 3.3%; an invented reason vocabulary overfit consistency and gutted usefulness | Output; evaluation credibility | State validation resolution; hold out samples; report slices |
| Upload/finalize error | Files cannot change after final; no guaranteed extensions or reschedules | Catastrophic | Submit by 10:30–11:00 UTC; verify slots; browser fallback; interview immediately |
| Adversarial inputs | May’s 29-ticket bank included prompt injection and jailbreaks; August had five planted injections | Output safety score | Treat all copy/media as untrusted; evidence-only claims; refusal/override tests |

## 8. The AI interview

The interview is 30 minutes, voice-based, and the judge has the submission [current]. The KB lists seven topics: overview; retrieval and agent architecture; safety risks and failure handling; implementation and code familiarity; testing and evaluation; production monitoring; and what makes the approach different [current]. The May probe order is the same: quick pitch → retrieval/architecture → safety/failure modes → implementation/code → evaluation → production monitoring → novelty [prior].

| Topic | What the judge is testing | Example probe (observed or documented) | High-signal shape |
|---|---|---|---|
| Overview | Can you state the problem and your approach? | “Walk me through what you built.” | One-sentence problem, architecture, key decision, result |
| Retrieval & architecture | Do you own the design? | “Why SQLite tools rather than one prompt?” “Where is the cutoff enforced?” | Name the tool, schema, fallback, and trade-off |
| Safety & failure handling | Do you know how it breaks? | “What happens with a post-cutoff delivery row?” “How do you handle injection in ad copy?” | Mechanism + test + residual risk |
| Implementation & code | Is the code yours? | “Which file computes the cap?” “What does this constant do?” “Why is this alias here?” | Exact file/value; no dead code |
| Testing & evaluation | Did you measure? | “How do you know all 500 are right?” “What did you revert?” | Sample accuracy, checker teeth, regression story, limits |
| Production monitoring | Would it survive real use? | “What would you monitor?” “What is the failure budget?” | Metrics, alerts, fallback, cost/latency |
| Novelty | Is there a defensible difference? | “Why is this better than a rules table?” | Specific design choice + evidence, not adjectives |

Observed probes are concrete: a dead model alias in the source; the median of up to five recent amounts used for variable expenses; whether salary or bills are processed first; a cache miss followed one second later by an attachment match; how correctness was known across all 250 requests; what the candidate designed versus what the AI wrote [secondary]. The judge is effectively running an offline analysis pass over the submission and turning claims, constants, dead paths, and README/code mismatches into questions [secondary; inference]. The answer shape that scores is boring: direct answer, exact value and file, one concrete detail, then stop; specificity is rewarded, preamble is not [secondary].

Preparation should therefore be code-grounded, not story-grounded: a constants sheet (formulas, cutoffs, cap composition, tie-breaks), three real failure stories with the fix and the measurement, a limitations list, and a “what I will not claim” list. The October winner kept exactly that list — the tied cases, any accuracy on hidden answers, and any claim that one model is simply better — and scored 25.8/30 [secondary]. The June winner’s interview (25.2/30) was a larger differentiator than code, with code scores within half a point of the next finishers: “The build gets you in the room. The interview is where rank gets decided” [secondary]. Treat the interview as the first tie-break and the cheapest axis to improve.

## 9. December operations

| Time (UTC) | Time (IST) | Event | Rule |
|---|---|---|---|
| Dec 12, 12:30 PM | 6:00 PM | Challenge starts | Email; 24-hour build [current] |
| Dec 13, 12:30 PM | 6:00 PM | Submission locks | Final Submit; files cannot change after [current] |
| Dec 13, 1:30 PM | 7:00 PM | AI interview closes | 30-minute voice interview; must start before [current] |
| Dec 14–15 | — | Live evaluation | — [current] |
| Dec 15 | — | Results | — [current] |

The deadline is **12:30 PM UTC**, not midnight; the prior report’s “12:30 UTC” is ambiguous and should be read as 12:30 PM [current]. The interview opens after submission and closes one hour after the submission lock, so a last-minute submission leaves at most 60 minutes for a 30-minute interview — with no guaranteed reschedule [current]. My recommended internal timeline is: final submission by 10:30–11:00 UTC, interview by 11:30–12:30 UTC, one hour of buffer.

Upload mechanics: three files, each up to 50 MB — `code.zip`, `output.csv`, `chat_transcript.zip` — via browser or the Orchestrate MCP server [current]. `code.zip` must include the runnable agent, evaluator, tools, prompts, dependency manifests, a README with one command to reproduce the CSV, the scored agent traces, `evaluation/evaluation.md` (one verdict per scored case with reason and relevant steps), and `evaluation/usage_report.md` (model calls, tokens, costs for the run that generated the submitted CSV) [current]. Exclude the supplied dataset, virtual environments, caches, build artifacts, `.git`, and secrets; put solution files directly in the ZIP, not a nested archive [current]. `output.csv` must be generated by the solution, with exactly 500 data rows, the exact header, UTF-8/LF, and compact JSON; it must not be hand-edited or post-processed to force a match [current]. `chat_transcript.zip` has `log.txt` and `agent-trace.zip` at its root, with no enclosing directory; `log.txt` uses the four-section per-turn format and `agent-trace.zip` has one subdirectory per tool [current].

After the interview, the live leaderboard shows the score and component scores [current]. Because files are locked at final submission, this is a verification step, not an iteration loop. Check that no component is zero before assuming a bad score is a judging issue — a zero chat or output usually means an upload or format problem that cannot be fixed after final.

Rewards: first place Claude Max and Codex Pro for six months each (worth $1,200), second three months each ($600), third two months each ($400), fourth Codex Pro two months ($200), fifth Codex Pro one month ($100); all participants receive a certificate and 10 AI Mock Interview credits; in-person Bangalore participants receive $100 in Codex credits, and participating in person does not affect the score [current].

## 10. Playbook: signal → weight → scored → how this build maximizes it → evidence

| Signal (weight) | What is scored | How this build maximizes it | Evidence |
|---|---|---|---|
| **Output 30%** | Per-case accuracy against hidden plans; eligibility; budget reconciliation; primary metric and secondary limit; metrics, comparisons, citations, rationale grounded in evidence by `as_of`; adversarial safety | Deterministic allocation from SQLite at `as_of`; `Decimal` arithmetic; budget identity to the cent; eligibility/cap gates; secondary-limit gate; real evidence IDs for every claim; rationale templates with exact numbers and “what would change”; 500-row contract checker plus 37-sample semantic tests; never hand-edit the CSV | KB [current]; December README [current]; May output rubric [prior] |
| **Code 30%** | Prior May architecture/prompt-tool sub-rubrics are hypotheses; December-specific sub-rubric remains unpublished | Approved deterministic build: typed retrieval, observable planner branches, traces, checker and evaluator; advisory seam off unless the measured activation gate passes | December KB [current]; May code rubric [prior]; participant decision in `todo.md` |
| **Interview 30%** | Technical depth/ownership 40; problem understanding/judgment 25; communication 20; honesty 15; judge has read the submission | Defense pack: architecture diagram, constants sheet, cutoff/cap/tie-break rules, three real failure stories, limitations, “what I did not claim”; timed mock; direct answer → file/value → evidence → limitation | KB topics [current]; May rubric [prior]; Devendra [secondary]; Karthik [secondary]; Earl Grey [secondary] |
| **Chat 10%** | Direction/ownership 35; specificity 25; iteration/verification 25; safety 15 | Append-only `log.txt` with the four sections every turn; record decisions, constraints, failures, fixes, verification; export `agent-trace.zip`; no inference machine-noise; verify archive root and no secrets | May chat rubric [prior]; December AGENTS.md [current]; 28/125 zero chat [secondary] |
| **Operational gate** | Three files ≤50 MB; final submission locks; interview closes 13:30 UTC; no extensions/reschedules | Submit by 10:30–11:00 UTC; interview immediately; browser fallback; pre-final slot and archive verification; live leaderboard check | KB [current]; December SUBMISSION.md [current] |
| **Tie-break (prior)** | Interview → Code → Output → Chat (May); October tie order is consistent with interview-first | Treat interview as a ranked axis; code second; do not let chat or output tie-break against you | May blog [prior]; CLIST October [secondary; inference] |

## 11. Implications for our build

1. **Keep the deterministic allocation core.** It is the only way to guarantee budget identity, eligibility, cutoff discipline, and byte-identical reruns — and the output axis rewards exactly those properties [current; prior].
2. **Make the deterministic agent surface observable.** The prior-edition model-assisted pattern is a scoring hypothesis, not the approved December implementation choice. Keep the selected scored path deterministic, with the advisory seam off; use traces, tool contracts, retrieval, planner branches, checker and evaluator to show the actual agent structure. Reconsider active advisory use only if the approved post-lock baseline-table gate is measured and passed.
3. **Treat the rationale as a scored field, not prose.** Every row needs exact numbers, evidence IDs, and a non-contradictory metric story; a generic rationale caps output at ~70 even when the allocation is right [prior]. Add an automated rationale-vs-metrics contradiction check.
4. **Make the evaluator a first-class artifact.** `evaluation/evaluation.md` must contain one verdict per scored case with reason and relevant steps; `evaluation/usage_report.md` must reconcile to the exact run (model calls, tokens, costs). If the runtime is zero-LLM, report 0 calls/0 tokens/$0 and say so; if the creative inspector uses a model, report it separately [current].
5. **Clean the code for the judge.** Remove dead aliases, unused imports, and unexecuted paths; make README claims match behavior; keep one command that reproduces `output.csv`; include a constants sheet for the interview [prior; secondary].
6. **Protect the transcript.** Build `log.txt` from the first turn with the four sections, record decisions and failures (not just actions), export `agent-trace.zip` with one subdir per tool, verify the outer archive’s root, and scan for secrets. A zero here is a 10-point loss and a top-rank killer [current; secondary].
7. **Prepare the interview before the last hour.** Write the defense pack during the build: architecture, formulas, cutoff rule, cap composition, tie-breaks, three failure stories, limitations, and what you will not claim. Run one timed mock. The interview is 30% and the first tie-break; October’s tie groups prove rank can turn on it [prior; secondary; inference].
8. **Submit early enough to interview.** Target final submission by 10:30–11:00 UTC, interview by 11:30–12:30 UTC, and keep an hour of buffer. Files lock at 12:30 PM UTC; the interview closes at 1:30 PM UTC; there are no guaranteed extensions or reschedules [current].
9. **Do not chase a fixed score.** Historical #1 totals range 72.5–88.6; October’s top 10 all scored at least 85.8. Aim for ≥86–88 with no weak axis and a clean transcript, then let the edition’s distribution decide [secondary; inference].
10. **Use the live leaderboard as a verification tool only.** After the interview, check that all four components are non-zero; a zero usually means an upload or format problem, and it cannot be fixed after final submission [current].

## 12. Contradictions, refinements, and unknowns versus the prior report

| Prior report | This lane’s finding | Evidence |
|---|---|---|
| “Recurring monthly program” | Editions were May, June, August, September, October, December — no July, no November. Plan for six editions, not twelve. | KB list [current]; contests archive [current] |
| “December 2026 runs Dec 12 12:30 UTC to Dec 13 12:30 UTC” | The official times are **12:30 PM UTC** both days (6:00 PM IST). A literal 00:30 reading is 12 hours off and would miss the lock. | KB [current]; landing page [current] |
| “Every top-10 finisher strong on all four” | True for May. Across four editions, 149/200 Top-50 were top-quartile on all four, 47 on three, 4 on two. Balance is dominant, not absolute. | May blog [prior]; four-edition report [prior] |
| May #1 76.0, June #1 72.5, August #1 84.2, October #1 88.6 | Correct; add September #1 80.0 and the top-50 bands (August 74.0–84.2; October 79.9–88.6; September #10 75.7). | CLIST [secondary] |
| May registered = 12,885 | The May blog and the “12,885 developers” post say 12,885; the four-edition post says 12,871. Treat 12,885 as the May figure and flag the inconsistency. | May blog [prior]; four-edition report [prior] |
| “Top 50 = 37 all-four + 11 on three” | Correct for May; the two remaining are unaccounted in that sentence. The four-edition total is 149 + 47 + 4 = 200. | May blog [prior]; four-edition report [prior] |
| Deterministic-only scored path | Prior-edition results suggest a potential code-score tradeoff, but do not establish December scoring or overturn the participant's decision. | May architecture table [prior]; participant decision in `todo.md` |
| “December sub-rubrics and tie-break are priors” | Still true. December has published only the four signal descriptions and weights; the May sub-rubrics and tie-break remain priors. October tie order is consistent with interview-first. | KB [current]; May blog [prior]; CLIST October [secondary; inference] |

**Unknowns.** December’s sub-rubrics, tie-break, output-safety weighting, judge rubric, and ranked-participant count are unpublished. The live leaderboard’s component visibility and the exact conversion from 69,592 registrations to ranked submissions are also unknown until results on Dec 15. Treat the score bands above as planning ranges, not predictions.

## 13. Source register

| # | Source | Publisher | Date | Type | Credibility |
|---|---|---|---|---|---|
| 1 | HackerRank Orchestrate (Knowledge Base) | HackerRank | Accessed 2026-12-13; “last updated 1 day ago” | Official/current | 98 |
| 2 | Orchestrate December 2026 landing page | HackerRank | Accessed 2026-12-13 | Official/current | 96 |
| 3 | December 2026 starter repository README | HackerRank / interviewstreet | 2026-12 | Official/current | 98 |
| 4 | December 2026 SUBMISSION.md | HackerRank / interviewstreet | 2026-12 | Official/current | 98 |
| 5 | December 2026 agent_trace_instructions.md | HackerRank / interviewstreet | 2026-12 | Official/current | 97 |
| 6 | December 2026 AGENTS.md | HackerRank / interviewstreet | 2026-12 | Official/current | 97 |
| 7 | December 2026 problem_statement.md | HackerRank / interviewstreet | 2026-12 | Official/current | 98 |
| 8 | Behind the Scenes of HackerRank Orchestrate | HackerRank (Vivek Ravisankar) | 2026-06-08 | Official/prior | 95 |
| 9 | What 12,885 Developers Taught Us About Building with AI | HackerRank (Danielle Bechtel) | 2026-06-10 | Official/prior | 94 |
| 10 | What we learned running an agentic hackathon with 30k+ hackers | HackerRank / rvivek (repost) | 2026-10-03 | Official/prior | 90 |
| 11 | Orchestrate May ’26 standings | CLIST | Accessed 2026-12-13 | Secondary mirror | 80 |
| 12 | Orchestrate June ’26 standings | CLIST | Accessed 2026-12-13 | Secondary mirror | 80 |
| 13 | Orchestrate August ’26 standings | CLIST | Accessed 2026-12-13 | Secondary mirror | 80 |
| 14 | Orchestrate September ’26 standings | CLIST | Accessed 2026-12-13 | Secondary mirror | 80 |
| 15 | Orchestrate October ’26 standings | CLIST | Accessed 2026-12-13 | Secondary mirror | 81 |
| 16 | “Proving deleted data is gone” (October winner write-up) | G. Karthik Koundinya | 2026-12-07 | Participant/winner | 86 |
| 17 | “How does an AI conduct a real interview?” | Devendra Reddy | 2026-08-10 | Participant analysis | 82 |
| 18 | “Building a notification router in 24 hours” | Devendra Reddy | 2026-08-09 | Participant | 80 |
| 19 | “Winning HackerRank Orchestrate: One Agent, One Tool, One Tuk Ride” | Saai Syvendra | 2026-05-25 | Participant/winner | 86 |
| 20 | “How I Went From #122 to #1…” | Sristee Shrivastava | 2026-06-30 | Participant/winner | 83 |
| 21 | August 2026 landing page | HackerRank | Accessed 2026-12-13 | Official/prior | 94 |
| 22 | June 2026 landing page | HackerRank | Accessed 2026-12-13 | Official/prior | 94 |
| 23 | September 2026 landing page | HackerRank | Accessed 2026-12-13 | Official/prior | 94 |
| 24 | October 2026 landing page | HackerRank | Accessed 2026-12-13 | Official/prior | 94 |
| 25 | “My First AI Judge Interview: What Could Possibly Go Wrong?” | Earl Grey (DEV) | 2026-09-17 | Participant | 75 |
| 26 | Contests archive | HackerRank | Accessed 2026-12-13 | Official/current | 94 |

**Confidence note.** The four-signal weights, December timeline, file rules, and output contract are high-confidence current facts. The May sub-rubrics, tie-break, justification cap, and correlation figures are high-confidence *prior* facts, not December guarantees. Edition scores and participant counts from CLIST and winner write-ups are secondary and occasionally disagree at the margins (for example, 1,343 vs 1,349 for May, 1,982 vs 1,983 for August, 12,871 vs 12,885 registrations). The October top-50 tie analysis is an inference from public rows, not a published rule.
