# Lane B — Problem and Dataset Feature Census

## Scope

This lane records the measured structure of the December request set and evidence databases. It complements the prior forensic report, which already established the cutoff, sample cap, funding gate, and budget identity. It does not infer a new rule where the task contract is ambiguous. Files under `dataset/` were read only. The machine-readable census is in `B-census.json`; rare features and request clusters are in `B-refined.json`.

## Request surface and sample coverage

The scored requests have 13 columns: `case_id`, `campaign_id`, `question`, `as_of`, `decision_deadline`, `budget_usd`, `objective`, `success_event`, `outcome_value_usd`, `incentive_cost_usd`, `secondary_metric`, `secondary_operator`, and `secondary_limit_pct`. The objective distribution is 418 `cost_per_outcome`, 52 `net_value`, and 30 `max_confirmed_outcomes`.

There are 329 distinct question strings across 500 rows; 171 strings occur twice, so 342 rows belong to duplicate pairs. The scored set contains 276 question templates not exactly represented by the 37 worked samples. Feature counts include 264 creative/ad-change, 175 proposed-test, 58 margin/contribution, 48 signed/incentive, 45 deadline/result-date, 19 peer, 14 video, six language, and one remaining-capacity request. Several dimensions overlap, so these are feature counts, not a partition.

The sample has weak coverage of these features: creative/ad-change 7, proposed-test 2, margin/contribution 2, signed/incentive 4, deadline/result-date zero, peer 1, video 2, language 1, and capacity 1. The refined question families include 40 threshold-gate, 40 booking-deadline, 18 shared-cap, 20 placement-review, 19 peer-benchmark, and 16 signed-contribution requests. Treat sample success as a baseline contract check, not as evidence that all scored phrasings or combinations are covered.

## Evidence inventory

The eight SQLite databases contain 1,239 case scopes, 2,155 delivery records, 4,571 outcome reports, 2,193 secondary reports, 792 ad-limit rows, 210 A/B arm rows, 594 video-segment metric rows, and 221 ads. These totals describe the supplied snapshot, not a general campaign dataset.

Important data-shape findings:

| Area | Census | Implementation consequence |
| --- | --- | --- |
| Scope caps | 593 null `max_spend_usd`; 80 of those are eligible case-scoped rows; 45 scope rows have null `case_id` | Preserve null as distinct from zero; isolate peer scopes |
| Ad-limit capacity | 774/792 rows have null `remaining_capacity`; 18 are non-null, including 17 refusal/zero-capacity rows | Do not interpret capacity units as dollars |
| Ad-limit versions | 194/424 scope-ad pairs have multiple rows: 174 with three rows and 20 with two | Resolve applicable latest-effective row deterministically |
| Settlement | 62 outcome rows and 77 secondary rows settle after the cutoff; all 77 secondary rows have a null numerator | Pending evidence cannot pass a confirmed-result gate |
| A/B shape | 98 comparisons; 84 with two arms and 14 with three | Do not hard-code a two-arm comparison |
| Candidates | 1,107 candidate pairs, about 2.2 per scored case; 41 cases have zero-outcome candidate pairs | Zero observed outcomes are not automatically missing candidates |

The ad-limit table includes a concrete unit warning: a sample row allows USD 55 while `remaining_capacity` is 12. That is not a 12-dollar spend ceiling. Capacity and spend caps must remain separate dimensions.

## Rare and high-risk families

Threshold-gate prompts ask whether a spend commitment can be made only after a minimum number of confirmed outcomes. The 40 cases have thresholds from 8 to 11 and span cost, net, and max-outcome objectives. The gate must be evaluated against confirmed outcomes, not point estimates or future-settling rows.

Booking-deadline and result-date requests require separate treatment of decision deadline and evidence settlement. The request’s deadline is not evidence that an outcome will settle before the decision. Deadline feasibility should only be emitted when the contract allows it and the necessary observed lag evidence exists.

Shared-cap prompts couple multiple ads to one ceiling. The cap cannot be independently applied to each ad and then double-counted. Placement-review requests require the actual approved placement/creative context to match the funded asset. Signed-contribution and incentive cases require the applicable signed value/cost evidence; generic outcome counts are not an adequate substitute for net value.

Peer requests must not let a benchmark brand’s scopes or deliveries become client evidence. Language and video cases require matching actual asset/variant or relevant segment evidence before making a creative claim. Proposed tests must remain recommendations, distinguished from completed results; test cost and timing must be checked against the request.

## Invariants and build implications

The worked sample outputs satisfy budget identity in 37/37 cases. Across 59 checked allocations, there are no sample cap or funding-gate violations; every allocation includes a decision-metric entry. The earlier forensic run also found latest-reported cutoff behavior on sample evidence, a three-way cap constraint, and objective-specific ranking. These facts should become explicit tests rather than implicit assumptions.

Recommended query-stage boundaries:

1. Parse the structured request and preserve its raw question and cutoff.
2. Resolve case-scoped eligible placements and candidate ads; keep peer scopes in a separate namespace.
3. Retrieve each evidence family with both case/scope filters and `reported_on <= as_of`.
4. Resolve effective limits and settlement status before calculating metrics.
5. Attach every derived metric to its source record IDs and calculation inputs.
6. Apply primary and secondary gates before allocation.
7. Assert per-case budget identity, scope/limit constraints, and citation membership in the read set.

The census supports a compact deterministic pipeline, but not a question-template lookup as the sole decision mechanism. Tests should combine rare features—for example a threshold with a shared cap, a signed contribution with a secondary limit, or a placement review with an A/B comparison—because isolated keyword fixtures will not detect interactions.

## Reproducibility

The census artifacts are generated by `forensics.py`, `forensics_checks.py`, and the probe scripts stored in this directory. The refined JSON records the query-family examples and counts. A later implementation should keep the source databases read-only and store the exact query results or selected IDs in each case trace. No dataset file was changed to produce this lane.
