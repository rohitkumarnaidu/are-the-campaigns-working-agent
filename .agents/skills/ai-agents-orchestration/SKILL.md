---
name: ai-agents-orchestration
description: Multi-agent orchestration, supervisor-worker architectures, state graph execution, tool routing, human-in-the-loop approval gates, and consensus loops. Use when designing, debugging, or extending multi-agent systems, agent state machines, or orchestrator loops.
---

# AI Agents Orchestration Skill

Comprehensive guide for designing, implementing, evaluating, and operating production-grade multi-agent architectures and workflow orchestrators.

## Core Architectural Patterns

### 1. Supervisor-Worker Pattern
- **Supervisor Agent**: Decomposes user goal into targeted sub-tasks, delegates to specialized domain workers, aggregates intermediate artifacts, and synthesizes final response.
- **Worker Agents**: Scoped domain agents (e.g., JobSearchAgent, ApplicationAgent, ResumeAgent) with isolated system prompts, deterministic tool registries, and scoped working memory.
- **Context Isolation**: Never dump global conversation history into worker agents. Pass only the sub-task description, bounded input context, and strict schema constraints.

### 2. State Graph & State Machine Execution
- **State Schema**: Immutable state container containing messages, task backlog, active agent pointer, artifacts map, and execution trace.
- **Transition Logic**: Conditional edges routing between nodes based on tool outputs, confidence scores, or human-in-the-loop decisions.
- **Cycle Guarding**: Enforce `max_iterations`, per-agent token/step budgets, and cycle-detection hash sets to prevent infinite recursive agent loops.

### 3. Approval Gates (Human-in-the-Loop)
- Distinguish between **read-only / safe actions** (immediate execution) and **state-mutating / external side-effect actions** (approval gated):
  - Safe: `browse_job_page`, `calculate_semantic_ats_score`, `search_knowledge_graph`
  - Gated: `send_email`, `submit_job_application`, `modify_connector_credentials`
- Orchestrator must suspend execution, persist checkpoint to state store, and return a structured `PENDING_APPROVAL` status with action preview and diff.

### 4. Resilient Tool Routing & Execution
- **Dynamic Tool Registry**: Dynamic binding based on agent role and workspace permissions.
- **Fail-Safe Dispatching**:
  - Never allow an unhandled tool exception to crash the orchestrator loop.
  - If a tool name is hallucinated or missing, invoke structured unrecognized-tool handler with actionable diagnostic feedback to allow agent self-correction.
  - Rate limiting & circuit breakers: Decorate third-party integrations with exponential backoff and trip breakers when external APIs return 5xx/429.

### 5. Multi-Replica State Persistence
- In distributed environments (K8s/Docker Swarm), local filesystem state stores (`FileStateStore`) cause silent state divergence across replicas.
- Always utilize distributed stores (Redis, Postgres / PGVector, S3/blob) for production checkpointing. Fallback to local files must emit high-severity observability alerts (`STATE_STORE_EPHEMERAL_FALLBACK`).
