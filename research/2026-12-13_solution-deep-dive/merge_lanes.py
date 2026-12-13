#!/usr/bin/env python3
"""Merge lane source/evidence JSONL files into the canonical run artifacts.

Reads research/<run>/lanes/*-sources.jsonl and *-evidence.jsonl, then appends
deduplicated rows to the run's sources.jsonl and evidence.jsonl using the
deep-research skill's own identity functions (stable ids, same schema).

Usage:
    py research/2026-12-13_solution-deep-dive/merge_lanes.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent
SKILL_SCRIPTS = RUN_DIR.parents[1] / ".agents" / "skills" / "deep-research" / "scripts"

sys.path.insert(0, str(SKILL_SCRIPTS))
import citation_manager as cm  # noqa: E402
import evidence_store as es  # noqa: E402


def read_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def locator_for(row: dict) -> str:
    for key in ("source_url", "raw_url", "url", "source_locator"):
        value = row.get(key)
        if value:
            return str(value).strip()
    return ""


def is_web(locator: str) -> bool:
    return locator.lower().startswith(("http://", "https://"))


def canonical_for(locator: str) -> str:
    if is_web(locator):
        return cm.canonicalize_locator(locator)
    # Local evidence (repo file, SQLite query, dataset row) keeps a stable
    # namespaced locator so ids stay reproducible.
    return "local:" + locator.replace("\\", "/").strip()


def main() -> None:
    sources_path = RUN_DIR / "sources.jsonl"
    evidence_path = RUN_DIR / "evidence.jsonl"
    existing_sources = {row["source_id"] for row in read_jsonl(sources_path)}
    existing_evidence = {row["evidence_id"] for row in read_jsonl(evidence_path)}

    source_files = sorted((RUN_DIR / "lanes").glob("*-sources.jsonl"))
    evidence_files = sorted((RUN_DIR / "lanes").glob("*-evidence.jsonl"))

    added_sources = added_evidence = 0
    duplicate_sources = duplicate_evidence = 0
    skipped_evidence: list[str] = []

    # Pass 1: register every lane source.
    for path in source_files:
        for row in read_jsonl(path):
            locator = locator_for(row)
            if not locator:
                continue
            canonical = canonical_for(locator)
            source_id = cm.compute_source_id(canonical)
            if source_id in existing_sources:
                duplicate_sources += 1
                continue
            record = {
                "source_id": source_id,
                "canonical_locator": canonical,
                "raw_url": locator if is_web(locator) else "",
                "title": row.get("title", ""),
                "authors": row.get("authors"),
                "year": row.get("year"),
                "source_type": row.get("source_type", "web" if is_web(locator) else "local"),
                "metadata_status": row.get("metadata_status", "unverified"),
                "registered_at": cm.datetime.now(cm.timezone.utc).isoformat(),
            }
            cm.append_jsonl(str(sources_path), record)
            existing_sources.add(source_id)
            added_sources += 1

    # Pass 2: evidence rows. Their source may only appear in the evidence file,
    # so register on demand as well.
    for path in evidence_files:
        for row in read_jsonl(path):
            locator = locator_for(row)
            quote = (row.get("evidence_quote") or row.get("quote") or "").strip()
            if not locator or not quote:
                skipped_evidence.append(f"{path.name}: missing locator or quote")
                continue
            canonical = canonical_for(locator)
            source_id = cm.compute_source_id(canonical)
            if source_id not in existing_sources:
                record = {
                    "source_id": source_id,
                    "canonical_locator": canonical,
                    "raw_url": locator if is_web(locator) else "",
                    "title": row.get("source_title", row.get("title", "")),
                    "authors": None,
                    "year": row.get("year"),
                    "source_type": "web" if is_web(locator) else "local",
                    "metadata_status": "unverified",
                    "registered_at": cm.datetime.now(cm.timezone.utc).isoformat(),
                }
                cm.append_jsonl(str(sources_path), record)
                existing_sources.add(source_id)
                added_sources += 1

            evidence_locator = row.get("locator") if isinstance(row.get("locator"), str) else None
            evidence_id = es.compute_evidence_id(source_id, quote, evidence_locator)
            if evidence_id in existing_evidence:
                duplicate_evidence += 1
                continue
            evidence_type = row.get("evidence_type", "direct_quote")
            if evidence_type not in {"direct_quote", "paraphrase", "data_point", "figure_reference", "methodology"}:
                evidence_type = "direct_quote"
            record = {
                "evidence_id": evidence_id,
                "source_id": source_id,
                "retrieval_query": row.get("section", path.stem),
                "locator": evidence_locator,
                "quote": quote,
                "evidence_type": evidence_type,
                "captured_at": es.datetime.now(es.timezone.utc).isoformat(),
            }
            es.append_jsonl(str(evidence_path), record)
            existing_evidence.add(evidence_id)
            added_evidence += 1

    summary = {
        "lane_source_files": len(source_files),
        "lane_evidence_files": len(evidence_files),
        "sources_total": len(existing_sources),
        "sources_added": added_sources,
        "sources_duplicate": duplicate_sources,
        "evidence_total": len(existing_evidence),
        "evidence_added": added_evidence,
        "evidence_duplicate": duplicate_evidence,
        "skipped_evidence": skipped_evidence,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
