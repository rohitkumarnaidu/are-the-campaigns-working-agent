#!/usr/bin/env python3
"""Lane B forensics: exhaustive, read-only census of the December 2026 dataset.

Writes B-census.json and prints a compact summary. No dataset mutation.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"
OUT = Path(__file__).resolve().parent / "lanes" / "B-census.json"


def db(name: str) -> sqlite3.Connection:
    return sqlite3.connect((DATA / name).resolve().as_uri() + "?mode=ro", uri=True)


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def counts(values) -> dict:
    return dict(sorted(Counter(values).items(), key=lambda kv: (-kv[1], str(kv[0]))))


def main() -> None:
    req = rows(DATA / "marketing_requests.csv")
    smp = rows(DATA / "sample_marketing_requests.csv")
    out = rows(DATA / "sample_output.csv")
    census: dict = {}

    # ---------------- requests ----------------
    budgets = [float(r["budget_usd"]) for r in req]
    questions = [r["question"] for r in req]
    qnorm = [re.sub(r"\s+", " ", q.strip().lower()) for q in questions]
    qcounts = Counter(qnorm)
    dup_rows = sum(c for c in qcounts.values() if c > 1)
    feat_patterns = {
        "signed_or_incentive": r"\bsigned\b|\bincentive\b|returns and offer credits",
        "language_or_locale": r"\blanguage\b|locali[sz]|\btranslat|\bspanish\b|\bfrench\b|\bgerman\b|\bjapanese\b|\benglish\b",
        "new_creative": r"\bnew (ad|creative|copy|image|video|opening|headline)|\bcreative\b|\bopening\b|\bthumbnail\b|\brewrite\b|\bcopy\b",
        "deadline_or_result_date": r"\bby 20\d\d-\d\d-\d\d\b|\bresult date\b|\bin time\b|\bdeadline\b|\bfits\b",
        "proposed_test": r"\btest\b|\bexperiment\b|\ba/b\b|\barm\b",
        "peer_or_competitor": r"\bpeer\b|\bcompetitor\b|\bother brands?\b|\bindustry\b",
        "video": r"\bvideo\b|\bmp4\b|\bplayback",
        "zero_outcome_language": r"\bzero\b|\bno confirmed\b|\bno outcomes?\b",
        "remaining_capacity": r"\bremaining capacity\b|\bcapacity\b",
        "margin_or_contribution": r"\bcontribution\b|\bmargin\b|\bnet value\b|\bnet\b",
    }
    flags = {k: [bool(re.search(p, q, re.I)) for q in questions] for k, p in feat_patterns.items()}
    census["requests"] = {
        "rows": len(req),
        "columns": list(req[0].keys()),
        "distinct_case_ids": len({r["case_id"] for r in req}),
        "objectives": counts(r["objective"] for r in req),
        "secondary_operators": counts(r["secondary_operator"] for r in req),
        "secondary_metrics": counts(r["secondary_metric"] for r in req),
        "success_events": counts(r["success_event"] for r in req),
        "campaigns": counts(r["campaign_id"] for r in req),
        "budget_usd": {
            "min": min(budgets), "max": max(budgets), "sum": sum(budgets),
            "median": statistics.median(budgets), "distinct": len(set(budgets)),
            "percentiles": {p: sorted(budgets)[int(len(budgets) * p / 100) - 1] for p in (10, 25, 50, 75, 90, 99)},
        },
        "as_of_range": [min(r["as_of"] for r in req), max(r["as_of"] for r in req)],
        "decision_deadline_range": [min(r["decision_deadline"] for r in req), max(r["decision_deadline"] for r in req)],
        "null_counts": {k: sum(1 for r in req if r[k] == "") for k in req[0]},
        "outcome_value_usd_nonnull": sum(1 for r in req if r["outcome_value_usd"] != ""),
        "incentive_cost_usd_nonnull": sum(1 for r in req if r["incentive_cost_usd"] != ""),
        "question_words": {
            "min": min(len(q.split()) for q in questions),
            "median": statistics.median(len(q.split()) for q in questions),
            "max": max(len(q.split()) for q in questions),
        },
        "duplicate_question_rows": dup_rows,
        "distinct_questions": len(qcounts),
        "feature_flags": {k: sum(v) for k, v in flags.items()},
        "feature_flag_by_objective": {
            k: counts(r["objective"] for r, f in zip(req, v) if f) for k, v in flags.items()
        },
        "budget_zero": sum(1 for b in budgets if b == 0),
        "secondary_limit_pct": counts(r["secondary_limit_pct"] for r in req),
    }

    # ---------------- sample requests ----------------
    census["sample_requests"] = {
        "rows": len(smp),
        "objectives": counts(r["objective"] for r in smp),
        "secondary_operators": counts(r["secondary_operator"] for r in smp),
        "campaigns": counts(r["campaign_id"] for r in smp),
        "budget_usd": {
            "min": min(float(r["budget_usd"]) for r in smp),
            "max": max(float(r["budget_usd"]) for r in smp),
            "sum": sum(float(r["budget_usd"]) for r in smp),
        },
        "feature_flags": {
            k: sum(bool(re.search(p, r["question"], re.I)) for r in smp) for k, p in feat_patterns.items()
        },
    }

    # ---------------- sample output ----------------
    allocs = [json.loads(r["allocations_json"]) for r in out]
    metrics = [json.loads(r["decision_metrics_json"]) for r in out]
    recs = [json.loads(r["creative_recommendations_json"]) for r in out]
    comps = [json.loads(r["comparisons_json"]) for r in out]
    evid = [json.loads(r["evidence_refs_json"]) for r in out]
    identity = []
    for r, a in zip(out, allocs):
        allocated = sum(float(x["allocation_usd"]) for x in a)
        identity.append(abs(allocated + float(r["unallocated_budget_usd"]) - float(
            next(s["budget_usd"] for s in smp if s["case_id"] == r["case_id"]))) < 0.005)
    statuses = Counter()
    sec_statuses = Counter()
    for m in metrics:
        for e in m:
            statuses[e["primary"]["status"]] += 1
            sec_statuses[e["secondary"]["status"]] += 1
    cmp_status = Counter(c["status"] for cs in comps for c in cs)
    source_prefix = Counter(e["source_id"].split("_")[0].split("-")[0] for es in evid for e in es)
    census["sample_output"] = {
        "rows": len(out),
        "allocations_total": sum(len(a) for a in allocs),
        "allocations_per_case": counts(len(a) for a in allocs),
        "allocation_amounts": counts(x["allocation_usd"] for a in allocs for x in a),
        "budget_identity_pass": sum(identity),
        "decision_metric_entries": sum(len(m) for m in metrics),
        "primary_statuses": dict(statuses),
        "secondary_statuses": dict(sec_statuses),
        "creative_nonempty_cases": sum(1 for x in recs if x),
        "creative_items_total": sum(len(x) for x in recs),
        "comparison_nonempty_cases": sum(1 for x in comps if x),
        "comparison_items_total": sum(len(x) for x in comps),
        "comparison_statuses": dict(cmp_status),
        "evidence_refs_total": sum(len(x) for x in evid),
        "evidence_refs_per_case": counts(len(x) for x in evid),
        "evidence_source_prefixes": dict(source_prefix),
        "unallocated_values": counts(r["unallocated_budget_usd"] for r in out),
        "changed_elements": counts(x["element"] for cs in recs for x in cs),
    }

    # ---------------- SQLite ----------------
    con = db("case_scopes.sqlite")
    scopes = con.execute("select count(*), sum(case when case_id is null then 1 else 0 end), "
                         "sum(case when eligible=1 then 1 else 0 end), sum(case when max_spend_usd is null then 1 else 0 end) "
                         "from case_scopes").fetchone()
    scope_by_case = Counter(r[0] for r in con.execute("select case_id from case_scopes where case_id is not null"))
    census["case_scopes"] = {
        "rows": scopes[0], "null_case_id_peer_scopes": scopes[1],
        "eligible_true": scopes[2], "null_max_spend": scopes[3],
        "scopes_per_case": counts(scope_by_case.values()),
        "distinct_cases": len(scope_by_case),
        "countries": len({r[0] for r in con.execute("select country from case_scopes")}),
        "platforms": dict(Counter(r[0] for r in con.execute("select platform from case_scopes"))),
        "channels": dict(Counter(r[0] for r in con.execute("select channel from case_scopes"))),
    }
    con.close()

    con = db("delivery_report.sqlite")
    d = con.execute("select count(*), sum(case when video_starts is not null then 1 else 0 end), "
                    "sum(spend_usd), min(delivery_date), max(delivery_date) from delivery_report").fetchone()
    con_ads = db("ads.sqlite")
    ad_ids = {r[0] for r in con_ads.execute("select ad_id from ads")}
    con_ads.close()
    delivery_ad_ids = [r[0] for r in con.execute("select ad_id from delivery_report")]
    unresolved = sum(1 for a in delivery_ad_ids if a not in ad_ids)
    census["delivery_report"] = {
        "rows": d[0], "video_starts_nonnull": d[1], "spend_sum": d[2],
        "delivery_date_range": [d[3], d[4]], "ads_unresolved": unresolved,
        "deliveries_per_scope": counts(r[0] for r in con.execute(
            "select count(*) from delivery_report group by scope_id")),
    }
    con.close()

    con = db("outcome_reports.sqlite")
    o = con.execute("select count(*), sum(case when stage='outcome' then 1 else 0 end), "
                    "sum(case when count is null then 1 else 0 end), sum(case when settles_on is not null then 1 else 0 end), "
                    "count(distinct event) from outcome_reports").fetchone()
    census["outcome_reports"] = {
        "rows": o[0], "stage_outcome": o[1], "null_count": o[2],
        "settles_on_nonnull": o[3], "distinct_events": o[4],
        "stages": dict(Counter(r[0] for r in con.execute("select stage from outcome_reports"))),
        "reported_on_range": con.execute("select min(reported_on), max(reported_on) from outcome_reports").fetchone(),
        "events_top": dict(Counter(r[0] for r in con.execute("select event from outcome_reports")).most_common(12)),
    }
    con.close()

    con = db("secondary_reports.sqlite")
    s = con.execute("select count(*), sum(case when numerator is null then 1 else 0 end), "
                    "sum(case when settles_on is not null then 1 else 0 end), count(distinct metric) from secondary_reports").fetchone()
    census["secondary_reports"] = {
        "rows": s[0], "null_numerator": s[1], "settles_on_nonnull": s[2], "distinct_metrics": s[3],
        "metrics": dict(Counter(r[0] for r in con.execute("select metric from secondary_reports")).most_common()),
        "reported_on_range": con.execute("select min(reported_on), max(reported_on) from secondary_reports").fetchone(),
    }
    con.close()

    con = db("ad_limits.sqlite")
    al = con.execute("select count(*), sum(case when remaining_capacity is null then 1 else 0 end), "
                     "sum(case when max_spend_usd is null then 1 else 0 end), count(distinct reason) from ad_limits").fetchone()
    census["ad_limits"] = {
        "rows": al[0], "null_remaining_capacity": al[1], "null_max_spend": al[2], "distinct_reasons": al[3],
        "reason_samples": [r[0] for r in con.execute("select distinct reason from ad_limits limit 8")],
        "effective_range": con.execute("select min(effective_on), max(effective_on) from ad_limits").fetchone(),
    }
    con.close()

    con = db("ab_tests.sqlite")
    ab = con.execute("select count(*), count(distinct comparison_id), count(distinct arm_id), "
                     "count(distinct changed_element), count(distinct delivery_id) from ab_tests").fetchone()
    census["ab_tests"] = {
        "rows": ab[0], "comparisons": ab[1], "arms": ab[2],
        "distinct_changed_element": ab[3], "distinct_deliveries": ab[4],
        "arms_per_comparison": counts(r[0] for r in con.execute(
            "select count(*) from ab_tests group by comparison_id")),
        "assignment_methods": dict(Counter(r[0] for r in con.execute("select assignment_method from ab_tests"))),
        "changed_element_values": dict(Counter(r[0] for r in con.execute("select changed_element from ab_tests"))),
    }
    con.close()

    con = db("video_segment_metrics.sqlite")
    v = con.execute("select count(*), count(distinct delivery_id) from video_segment_metrics").fetchone()
    census["video_segment_metrics"] = {
        "rows": v[0], "deliveries": v[1],
        "segments_per_delivery": counts(r[0] for r in con.execute(
            "select count(*) from video_segment_metrics group by delivery_id")),
        "cta_per_100_playbacks_samples": [round(r[0], 3) for r in con.execute(
            "select 100.0*cta_clicks/nullif(playbacks_at_end-playbacks_at_start,0) from video_segment_metrics limit 5")],
    }
    con.close()

    con = db("ads.sqlite")
    ads = con.execute("select count(*), count(distinct campaign_id), count(distinct brand) from ads").fetchone()
    census["ads"] = {
        "rows": ads[0], "campaigns": ads[1], "brands": ads[2],
        "media_types": dict(Counter((r[0] or "none").rsplit(".", 1)[-1].lower() for r in con.execute(
            "select media_path from ads"))),
        "source_values": dict(Counter(r[0] for r in con.execute("select ad_source from ads"))),
    }
    con.close()

    # ---------------- written artifacts ----------------
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(census, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "out": str(OUT.relative_to(ROOT)),
        "requests": census["requests"]["rows"],
        "objectives": census["requests"]["objectives"],
        "operators": census["requests"]["secondary_operators"],
        "feature_flags": census["requests"]["feature_flags"],
        "duplicate_question_rows": census["requests"]["duplicate_question_rows"],
        "sample_allocations": census["sample_output"]["allocations_total"],
        "budget_identity_pass": census["sample_output"]["budget_identity_pass"],
        "metric_entries": census["sample_output"]["decision_metric_entries"],
        "creative_cases": census["sample_output"]["creative_nonempty_cases"],
        "comparison_cases": census["sample_output"]["comparison_nonempty_cases"],
        "changed_elements": census["ab_tests"]["distinct_changed_element"],
        "null_scope_caps": census["case_scopes"]["null_max_spend"],
        "remaining_capacity_nulls": census["ad_limits"]["null_remaining_capacity"],
    }, indent=2))


if __name__ == "__main__":
    main()
