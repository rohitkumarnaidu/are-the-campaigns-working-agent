---
name: loop-engineering
description: Autonomous agent decision loop engineering, state graph execution, and convergence guarantees. Covers ReAct, Plan-and-Solve, Reflexion, cycle detection, infinite loop breaking, state machine transitions, circuit breakers, and deterministic fallback routing. Use when architecting agent reasoning loops, preventing infinite tool repetition, or stabilizing autonomous agent trajectories.
---

# Autonomous Agent Loop Engineering & Convergence Guide

## 1. Overview & Loop Dynamics

An autonomous agent's execution loop is a state machine governing the interaction between model reasoning, external environment perception, and tool invocation.

Naive while-loops without loop engineering suffer from four fatal failure modes:
1. **Tool Invocation Stagnation (Infinite Loops)**: Agent calls the exact same tool with the exact same arguments repeatedly.
2. **Semantic Oscillation**: Agent alternates between two related actions (e.g. `search_google("api")` -> `search_bing("api")` -> `search_google("api")`) without making progress.
3. **Internal Monologue Runaway**: Model generates reasoning without emitting executable actions until token budgets are exhausted.
4. **Error Amnesia**: Model receives an error message, fails to adapt, and repeats the identical failing operation.

---

## 2. Loop Topologies

```
[User Task]
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. Plan-and-Solve Topology                                  │
│    [Planner Engine] ──► Generates DAG of sub-tasks          │
│                              │                              │
│                              ▼                              │
│ 2. ReAct Execution Engine                                   │
│    ┌──► [Thought: Formulate hypothesis]                     │
│    │    [Action: Execute typed tool]                        │
│    │    [Observation: Inspect environment output]           │
│    └─── [Loop Evaluation: Did step succeed?]                │
│                              │                              │
│                              ▼                              │
│ 3. Reflexion & Self-Correction Engine                       │
│    [Failure Evaluator] ──► Verbal Critique                  │
│                              │                              │
│                              ▼                              │
│    [Episodic Memory Update] ──► Retry with Injected Insight │
└─────────────────────────────────────────────────────────────┘
```

### Comparative Loop Topologies:
- **ReAct (Reason + Act)**: Interleaves thinking with action. Fast, reactive, best for tool-heavy investigation and simple multi-step lookups.
- **Plan-and-Solve**: Decouples macro-planning from micro-execution. Generates an explicit dependency DAG of sub-goals before executing steps. Reduces distraction.
- **Reflexion (Shinn et al.)**: Implements verbal reinforcement learning. When an execution fails, the agent writes a self-critique into working memory before retrying.

---

## 3. Loop Guardrails & Convergence Engineering

```
┌───────────────────────────────────────────────────────────┐
│                    Loop Safety Guardrails                 │
│                                                           │
│  [Step Budget Monitor]     [Action Hash Tracker]          │
│  (Max 15 iterations)       (Exact duplicate detection)    │
│            │                             │                │
│            ▼                             ▼                │
│  [Token Budget Monitor]    [Semantic Cycle Detector]      │
│  (Max 30k tokens)          (Cosine similarity on actions) │
│            │                             │                │
│            └──────────────┬──────────────┘                │
│                           ▼                               │
│            [Circuit Breaker / Interceptor]                │
│          - Inject Loop Break Warning                      │
│          - Fallback to Rule-Based Routing                 │
│          - Escalate to Human Operator                     │
└───────────────────────────────────────────────────────────┘
```

### 3.1 Exact Repetition & Hash Tracking
Store SHA-256 hashes of `(tool_name, sorted(args.items()))`:

```python
import hashlib
import json
from typing import Dict, Any, List

class LoopMonitor:
    def __init__(self, max_steps: int = 15, max_identical_actions: int = 2):
        self.max_steps = max_steps
        self.max_identical_actions = max_identical_actions
        self.step_count = 0
        self.action_history: List[str] = []

    def record_action(self, tool_name: str, args: Dict[str, Any]) -> None:
        self.step_count += 1
        action_signature = f"{tool_name}:{json.dumps(args, sort_keys=True)}"
        action_hash = hashlib.sha256(action_signature.encode()).hexdigest()
        self.action_history.append(action_hash)

    def check_loop_violation(self) -> str | None:
        if self.step_count >= self.max_steps:
            return "CIRCUIT_BREAKER_MAX_STEPS_EXCEEDED"
        
        # Check if identical action occurred consecutively
        if len(self.action_history) >= self.max_identical_actions:
            recent = self.action_history[-self.max_identical_actions:]
            if len(set(recent)) == 1:
                return "CIRCUIT_BREAKER_IDENTICAL_ACTION_LOOP"
        return None
```

---

## 4. Reflexion: Verbal Self-Correction Loop

When a tool fails or an assertion fails, prompt the model to reflect on why it failed before issuing another tool call:

```markdown
<system_reflection_prompt>
CRITICAL OBSERVATION: Your previous tool execution failed with error:
{tool_error_message}

Before selecting another tool or repeating this action, perform a mandatory reflection:
1. Root Cause: Why did this call fail? (e.g. invalid parameter format, missing prerequisite data, non-existent entity).
2. Action Correction: What alternative tool or modified parameters will bypass this error?
3. Rule Update: What operational constraint will you follow for the remainder of this session?
</system_reflection_prompt>
```

---

## 5. Deterministic Fallbacks & Graceful Degradation

If the agent loop triggers a circuit breaker:
1. **Rule-Based Fallback**: Terminate autonomous ReAct reasoning and execute a deterministic backup script (e.g. standard keyword search or cached profile retrieval).
2. **State Preservation**: Persist the entire execution snapshot to the database with status `BLOCKED_NEEDS_REVIEW`.
3. **Structured User Escalation**: Inform the user with exact diagnostics:
   - What the agent was attempting to do.
   - Which tool repeatedly stalled or failed.
   - Recommended resolution or manual intervention required.
