#!/usr/bin/env python3
"""Audit citation/bibliography consistency before running the skill validators.

Usage:
    py research/2026-12-13_solution-deep-dive/audit_citations.py
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

REPORT = Path(__file__).resolve().parent / "report.md"


def main() -> int:
    text = REPORT.read_text(encoding="utf-8")
    body, _, bib = text.partition("\n## Bibliography")
    if not bib:
        print("ERROR: no '## Bibliography' section")
        return 1

    used = [int(n) for n in re.findall(r"\[(\d+)\]", body)]
    entries = [int(n) for n in re.findall(r"^\[(\d+)\]", bib, re.MULTILINE)]
    used_set, entry_set = set(used), set(entries)

    problems = 0
    if not entries:
        print("ERROR: bibliography has no entries")
        return 1
    gaps = sorted(set(range(1, max(entries) + 1)) - entry_set)
    if gaps:
        problems += 1
        print(f"ERROR gaps in bibliography numbering: {gaps}")
    missing = sorted(used_set - entry_set)
    if missing:
        problems += 1
        print(f"ERROR citations missing from bibliography: {missing}")
    unused = sorted(entry_set - used_set)
    if unused:
        print(f"WARN unused bibliography entries: {unused}")
    dupes = [n for n, c in Counter(used).items() if c == 1]
    never_cited = sorted(set(entries) - set(dupes) - used_set)
    if never_cited:
        print(f"WARN entries cited zero times: {never_cited}")

    print(f"citations in body: {len(used)} occurrences, {len(used_set)} unique")
    print(f"bibliography entries: {len(entries)} (max {max(entries)})")
    print(f"most cited: {Counter(used).most_common(8)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
