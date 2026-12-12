---
name: context-engineering
description: Production context window management, long-context retrieval, prompt caching economics, and dynamic context compaction. Covers lost-in-the-middle mitigations, multi-tiered memory systems, token budgeting, semantic pruning, and KV-cache optimization for autonomous AI agents and LLM applications. Use when optimizing context utilization, reducing token costs, or managing long-running conversation state.
---

# Context Engineering & Memory Architecture Guide

## 1. Overview & The Context Economy

As foundation model context windows expand from 8k to 128k, 200k, and 1M+ tokens, naive stuffing of raw data leads to three severe failure modes:
1. **The "Lost-in-the-Middle" Degradation**: U-shaped attention curves where recall drops by up to 40% when critical facts reside in the middle 20%–80% of long contexts.
2. **Exponential Latency & Quadratic Cost**: Attention computation scales quadratically $O(N^2)$ or linearly $O(N)$ with KV-cache memory footprints, swelling time-to-first-token (TTFT).
3. **Context Poisoning & Distraction**: Accumulation of noisy tool traces, outdated system instructions, and irrelevant documents degrades multi-hop reasoning accuracy.

**Context Engineering** is the discipline of dynamically curating, ordering, compacting, and caching the token payload to maximize model reasoning fidelity per token spent.

---

## 2. Attention Geometry & Placement Optimization

```
Attention
Weight
  ▲
  │  High Attention (Primacy)                    High Attention (Recency)
1.0│  ██████                                                    ██████
  │  ██████                                                    ██████
0.6│  ██  ██                                                    ██  ██
  │  ██  ██            "Lost-in-the-Middle" Dip                ██  ██
0.2│  ██  ████████████████████████████████████████████████████████  ██
0.0└──┴───────────────┴────────────────────────────┴───────────────┴────►
      0%             20%                          80%             100%
                Context Window Position (Beginning to End)
```

### Strategic Placement Hierarchy:
1. **The Primacy Zone (First 0%–15%)**:
   - System prompt & role definition.
   - Strict operational negative constraints.
   - Core JSON output schemas.
   - Canonical few-shot demonstration pairs.
2. **The Passive Zone (Middle 15%–85%)**:
   - Long background documents, static knowledge bases, and large reference corpora.
   - Always structure with explicit XML tags (e.g. `<reference_document id="1">...</reference_document>`) with short index summaries at the start.
3. **The Recency Zone (Last 85%–100%)**:
   - Ephemeral working memory & tool observations.
   - Most recent user instruction.
   - Final constraint reminders (e.g. `Remember: Output MUST be valid JSON only`).

---

## 3. Prompt Caching Mechanics & KV-Cache Economics

Modern frontier models (Claude 3.5 Sonnet, GPT-4o, Gemini 1.5) support prefix prompt caching. To maximize cache hit rates:

### The Deterministic Prefix Rule
Context must be structured so that invariant tokens precede dynamic tokens:

$$\text{Prompt} = \underbrace{\text{System Prompt} + \text{Tool Schemas} + \text{Few-Shot Demos}}_{\textbf{Static Cached Prefix (TTL 5m-1h, 80-90\% cheaper)}} + \underbrace{\text{Session History}}_{\textbf{Growing}} + \underbrace{\text{Current Turn}}_{\textbf{Dynamic}}$$

- Changing a single character in the static prefix invalidates the entire cache downstream.
- Never inject timestamps, random UUIDs, or dynamic counters into the first $K$ tokens.

---

## 4. Multi-Tiered Memory Architecture

```
┌────────────────────────────────────────────────────────┐
│               Context Memory Hierarchy                 │
│                                                        │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Tier 1: In-Context Working Memory (Scratchpad)  │  │
│  │  - Active ReAct trace, ephemeral tool results    │  │
│  │  - Volatile; cleared upon task completion        │  │
│  └────────────────────────┬─────────────────────────┘  │
│                           │ Eviction / Compaction      │
│                           ▼                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Tier 2: Short-Term Session Memory (Episodic)    │  │
│  │  - Rolling conversation buffer (Last N turns)    │  │
│  │  - Compressed historical summary (LLM condensed) │  │
│  └────────────────────────┬─────────────────────────┘  │
│                           │ Periodic Archival          │
│                           ▼                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Tier 3: Long-Term Persistent Memory (Semantic)  │  │
│  │  - Vector Store (pgvector / HNSW) for RAG        │  │
│  │  - Relational entities (PostgreSQL) for profiles │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

---

## 5. Dynamic Context Compaction Algorithms

### 5.1 Rolling Buffer with Incremental Summarization
When session history exceeds a high-water mark (e.g. 75% of context window):
1. **Partition History**: Divide messages into `Stable Historical Chunk` (turns $1$ to $N-4$) and `Active Head Chunk` (last 4 turns).
2. **Condense Stable Chunk**: Invoke a fast Tier-1 model (GPT-4o-mini / Flash) with an extractive summarization prompt preserving:
   - User identity, preferences, and explicit constraints.
   - Decisions finalized and tools executed with key entity IDs.
   - Unresolved action items.
3. **Reassemble Context**:
   `[System Prompt] + [Historical Summary] + [Active Head Chunk]`

### 5.2 Tool Output Semantic Pruning
Raw tool outputs (e.g. 50-row SQL dumps, full HTML scrapes) quickly exhaust context budgets.
- **Rule**: Never feed raw HTML to the reasoning loop. Use Markdown extractors (Readability, BeautifulSoup) to strip scripts, styles, and SVG paths.
- **Pagination & Slicing**: Default tools to returning top 5 items + total count, offering a `fetch_more(page=2)` follow-up.
