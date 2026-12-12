---
name: agentic-workflows
description: Architecture, design patterns, and operational standards for autonomous agentic workflows, ReAct loops, planning & sub-goal decomposition, memory architectures, error self-healing, and deterministic fallbacks.
---

# Agentic Workflows Skill

Standardized practices for architecting, debugging, and scaling autonomous agent workflows and cognitive architectures.

## Cognitive Architectures

### 1. The ReAct Loop (Reason + Act)
- **Step 1: Thought**: Agent reasons over current state, previous observations, and remaining sub-goals.
- **Step 2: Action**: Agent selects a tool from its scoped registry and formats typed arguments.
- **Step 3: Observation**: Environment executes the tool and injects deterministic results or structured errors.
- **Step 4: Reflection**: Agent inspects observation, detects errors/hallucinations, and adjusts strategy.

### 2. Multi-Tiered Memory Architecture
- **Working Memory**: In-context scratchpad containing active task, current step, and immediate tool returns.
- **Episodic Memory**: Checkpointed conversation threads, user interactions, and past task executions indexed in state store.
- **Semantic Memory**: Knowledge graph, document chunks, and resume profiles stored in vector and graph databases.
- **Procedural Memory**: System prompts, tool descriptions, and few-shot exemplars defining agent capabilities.

### 3. Error Recovery & Self-Healing
- **Structured Error Feedback**: When a tool fails (e.g. invalid arguments, 404, rate limit), return the exact error message with actionable correction advice.
- **Unrecognized Tool Handling**: If an agent hallucinations a non-existent tool name, do NOT return generic mocks. Log the hallucination, list available valid tools, and guide the agent to re-select.
- **Budget Exhaustion Protection**: Strictly monitor token count, tool call count, and wall-clock time. If budget expires, gracefully synthesize best-effort response and notify user.

### 4. Deterministic Fallback Policies
- Fallback paths must be **explicit, observable, and testable**.
- Never implement silent drops (`pass`) in fallback handlers.
- Emit structured logs, increment metric counters, and alert administrators when system transitions from primary to fallback modes.
