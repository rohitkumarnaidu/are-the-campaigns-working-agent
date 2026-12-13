#!/usr/bin/env python3
"""Lane B refinement: rare features, intent clusters, and sample invariants."""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"
OUT = Path(__file__).resolve().parent / "lanes" / "B-refined.json"


def db(name: str) -> sqlite3.Connection:
    return sqlite3.connect((DATA / name).resolve().as_uri() + "?mode=ro", uri=True)


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    req = rows(DATA / "marketing_requests.csv")
    smp = rows(DATA / "sample_marketing_requests.csv")
    out = rows(DATA / "sample_output.csv")
    refined: dict = {}

    # duplicate question structure
    groups = Counter(re.sub(r"\s+", " ", r["question"].strip().lower()) for r in req)
    dup_groups = [v for v in groups.values() if v > 1]
    refined["duplicates"] = {
        "distinct_questions": len(groups),
        "groups_with_duplicates": len(dup_groups),
        "rows_in_duplicate_groups": sum(dup_groups),
        "excess_rows": sum(dup_groups) - len(dup_groups),
        "max_group": max(groups.values()),
        "group_size_distribution": dict(Counter(groups.values())),
    }

    # eligible scope caps
    con = db("case_scopes.sqlite")
    refined["scope_caps"] = {
        "all_null_cap": con.execute("select count(*) from case_scopes where max_spend_usd is null").fetchone()[0],
        "eligible_null_cap": con.execute("select count(*) from case_scopes where eligible=1 and max_spend_usd is null").fetchone()[0],
        "case_scoped_null_cap": con.execute("select count(*) from case_scopes where case_id is not null and max_spend_usd is null").fetchone()[0],
        "eligible_case_scoped_null_cap": con.execute("select count(*) from case_scopes where case_id is not null and eligible=1 and max_spend_usd is null").fetchone()[0],
        "eligible_counts": dict(Counter(r[0] for r in con.execute("select eligible from case_scopes"))),
        "eligible_by_case_scope": con.execute(
            "select sum(case when eligible=1 then 1 else 0 end), sum(case when eligible=0 then 1 else 0 end) "
            "from case_scopes where case_id is not null").fetchone(),
        "eligible_values": dict(Counter(r[0] for r in con.execute("select eligible from case_scopes"))),
    }
    # eligible scale: 1/0 vs true/false
    con.close()

    con = db("ad_limits.sqlite")
    rc = [dict(zip(("limit_id", "scope_id", "ad_id", "max_spend_usd", "remaining_capacity", "effective_on", "reported_on", "reason"),
                   r)) for r in con.execute(
        "select limit_id, scope_id, ad_id, max_spend_usd, remaining_capacity, effective_on, reported_on, reason "
        "from ad_limits where remaining_capacity is not null")]
    refined["remaining_capacity"] = {
        "nonnull": len(rc),
        "rows": rc,
        "refusal_rows": sum(1 for r in rc if "no remaining" in (r["reason"] or "").lower()
                            or "cannot" in (r["reason"] or "").lower()
                            or "blocked" in (r["reason"] or "").lower()),
        "zero_or_negative_max": sum(1 for r in rc if r["max_spend_usd"] <= 0),
    }
    con.close()

    # intent clusters (explicit phrase sets; a question can match several)
    clusters = {
        "creative_or_ad_change": r"\bnew (ad|creative|copy|image|video|opening|headline)|\bchange (the|our)|"
                                  r"\bpropose|\bcreative\b|\bopening\b|\bthumbnail\b|\bheadline\b|\bcaption\b|"
                                  r"\bwhich ad\b|\bwhat should we (change|try|test)\b",
        "comparison_validity": r"\b(a/b|ab test|arm|comparison|experiment)\b.*\b(valid|fair|confound|clean|trust|believe|contaminat|result)\b|"
                               r"\b(valid|fair|confound|clean|trust|believe|contaminat)\b.*\b(a/b|ab test|arm|comparison|experiment)\b",
        "propose_test": r"\bpropose\b.*\b(test|experiment)|\bshould we (test|run)|\bnew test\b|\bdesign a test\b",
        "language": r"\blanguage\b|\btranslat|\bmarathi\b|\bspanish\b|\bfrench\b|\bgerman\b|\bjapanese\b|\benglish\b",
        "deadline": r"\bfits?\b.*\b(deadline|date)\b|\bby 20\d\d-\d\d-\d\d\b|\bresult date\b|\bin time for\b|"
                    r"\bdecision deadline\b|\barrive by\b|\bready by\b",
        "peer": r"\bpeer\b|\bcompetitor\b|\bother brands?\b|\bindustry\b",
        "video": r"\bvideo\b|\bmp4\b|\bplayback",
        "incentive_or_signed": r"\bincentive\b|\bsigned\b|\breturns?\b.*\bcredits?\b",
        "net_value_language": r"\bnet value\b|\bcontribution\b|\bmargin\b|\bnet\b",
        "zero_outcomes": r"\bzero (confirmed )?(outcomes?|units)\b|\bno (confirmed )?outcomes?\b|\bnone confirmed\b",
        "remaining_capacity": r"\bremaining capacity\b|\bcapacity\b",
        "budget_split": r"\bsplit\b|\ballocate\b|\bwhich .* should lead\b|\bhow much\b|\bbudget\b",
    }
    intent = {}
    for name, pattern in clusters.items():
        hit_req = [r for r in req if re.search(pattern, r["question"], re.I)]
        hit_smp = [r for r in smp if re.search(pattern, r["question"], re.I)]
        intent[name] = {
            "scored": len(hit_req),
            "sample": len(hit_smp),
            "by_objective": dict(Counter(r["objective"] for r in hit_req)),
            "examples": [(r["case_id"], r["objective"], r["question"][:220]) for r in hit_req[:4]],
        }
    refined["intents"] = intent

    # parameters present in question text
    refined["question_parameters"] = {
        "mentions_dollar_amount": sum(bool(re.search(r"\$\s?\d", r["question"])) for r in req),
        "mentions_date": sum(bool(re.search(r"20\d\d-\d\d-\d\d", r["question"])) for r in req),
        "mentions_percent": sum(bool(re.search(r"\d+(\.\d+)?\s?%", r["question"])) for r in req),
        "mentions_block": sum(bool(re.search(r"\bblock\b", r["question"], re.I)) for r in req),
        "mentions_eligible": sum(bool(re.search(r"\beligible\b", r["question"], re.I)) for r in req),
    }

    # sample invariants: budget identity, cap bounds, funding gate
    scopes = {r[0]: {"cap": r[1], "eligible": r[2], "case_id": r[3]}
              for r in db("case_scopes.sqlite").execute(
                  "select scope_id, max_spend_usd, eligible, case_id from case_scopes")}
    limits: dict[tuple[str, str], list[tuple[str, float, str]]] = {}
    for r in db("ad_limits.sqlite").execute(
            "select scope_id, ad_id, max_spend_usd, effective_on, reported_on from ad_limits"):
        limits.setdefault((r[0], r[1]), []).append((r[4], r[3], r[2]))
    sample_budget = {r["case_id"]: float(r["budget_usd"]) for r in smp}
    sample_asof = {r["case_id"]: r["as_of"] for r in smp}

    cap_violations = []
    identity_fail = []
    gate_violations = []
    for r in out:
        case = r["case_id"]
        allocs = json.loads(r["allocations_json"])
        metrics = json.loads(r["decision_metrics_json"])
        total = sum(float(a["allocation_usd"]) for a in allocs)
        if abs(total + float(r["unallocated_budget_usd"]) - sample_budget[case]) > 0.005:
            identity_fail.append(case)
        for a in allocs:
            sid = a["scope"]["scope_id"]
            amt = float(a["allocation_usd"])
            sc = scopes.get(sid)
            if sc and sc["cap"] is not None and amt > sc["cap"] + 0.005:
                cap_violations.append((case, sid, "scope", amt, sc["cap"]))
            key = (sid, a["ad_variant_id"])
            asof = sample_asof[case]
            eff = [x for x in limits.get(key, []) if x[0] <= asof and x[1] <= asof]
            if eff:
                eff.sort()
                lim = eff[-1][2]
                if amt > lim + 0.005:
                    cap_violations.append((case, sid, "ad_limit", amt, lim))
        alloc_keys = {(a["scope"]["scope_id"], a["ad_variant_id"]) for a in allocs}
        for m in metrics:
            key = (m["scope"]["scope_id"], m["ad_variant_id"])
            if m["secondary"]["meets_limit"] is False and key in alloc_keys:
                gate_violations.append((case, key))
    refined["sample_invariants"] = {
        "budget_identity_failures": identity_fail,
        "cap_violations": cap_violations,
        "gate_violations": gate_violations,
        "allocations_checked": sum(len(json.loads(r["allocations_json"])) for r in out),
    }

    # pairing: every allocated (scope, ad) should have a decision metric entry
    missing_metric_pairs = []
    for r in out:
        allocs = json.loads(r["allocations_json"])
        metrics = json.loads(r["decision_metrics_json"])
        pairs = {(m["scope"]["scope_id"], m["ad_variant_id"]) for m in metrics}
        for a in allocs:
            if (a["scope"]["scope_id"], a["ad_variant_id"]) not in pairs:
                missing_metric_pairs.append((r["case_id"], a["scope"]["scope_id"], a["ad_variant_id"]))
    refined["sample_invariants"]["allocation_without_metric"] = missing_metric_pairs

    OUT.write_text(json.dumps(refined, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "duplicates": refined["duplicates"],
        "scope_caps": refined["scope_caps"],
        "remaining_capacity": {k: v for k, v in refined["remaining_capacity"].items() if k != "rows"},
        "intent_counts": {k: (v["scored"], v["sample"]) for k, v in intent.items()},
        "question_parameters": refined["question_parameters"],
        "sample_invariants": refined["sample_invariants"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
