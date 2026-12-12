---
name: agent-building
description: Comprehensive blueprint for designing, implementing, testing, and hardening autonomous AI agents from scratch. Covers BaseAgent architecture, AgentCard contracts, ReAct reasoning loops, typed tool definitions, state persistence, memory tiers, human-in-the-loop approval gates, and error self-healing.
---

# Autonomous Agent Engineering & Architecture Guide

## 1. Overview & Core Philosophy

An **autonomous agent** is a software entity that perceives its environment through data/tools, makes multi-step decisions using a foundation model, acts upon external systems through typed tools, and adapts its trajectory via reflection and error feedback.

Building production-grade agents requires disciplined separation between:
1. **Cognitive State** (System prompt, reasoning trace, working memory).
2. **Action Boundary** (Strictly typed Pydantic tool interfaces).
3. **Execution Runtime** (Loop governance, circuit breakers, timeout/token quotas).
4. **Governance Layer** (Human-in-the-loop approval gates, audit logging).

---

## 2. Agent Core Anatomy

```
┌────────────────────────────────────────────────────────┐
│                      Agent Runtime                     │
│                                                        │
│  ┌──────────────────┐            ┌──────────────────┐  │
│  │   Agent Card     │            │   Memory Tiers   │  │
│  │  - Metadata      │            │  - Working State │  │
│  │  - Role / Goals  │            │  - Episodic (DB) │  │
│  │  - Tool Registry │            │  - Vector/RAG    │  │
│  └────────┬─────────┘            └────────┬─────────┘  │
│           │                               │            │
│           ▼                               ▼            │
│  ┌──────────────────────────────────────────────────┐  │
│  │             ReAct Loop Engine (LLM)              │  │
│  │       Thought ──► Action ──► Observation         │  │
│  └──────────────────────┬───────────────────────────┘  │
│                         │                              │
│                         ▼                              │
│  ┌──────────────────────────────────────────────────┐  │
│  │            Security & Governance Filter          │  │
│  │       [Risk Scoring] ──► [HITL Approval Gate]    │  │
│  └──────────────────────┬───────────────────────────┘  │
│                         │                              │
│                         ▼                              │
│  ┌──────────────────────────────────────────────────┐  │
│  │                 Tool Executor                    │  │
│  │   - Pydantic Validation   - Idempotency Keys     │  │
│  │   - Error Diagnostic      - Rate Limiter         │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

### 2.1 The AgentCard Contract
Every agent must define an explicit contract before deployment:

```python
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AgentCard(BaseModel):
    agent_id: str = Field(..., description="Unique slug identifier (e.g., job_search_agent)")
    role: str = Field(..., description="High-level functional persona")
    version: str = Field(default="1.0.0")
    capabilities: List[str] = Field(..., description="Explicit tasks this agent can perform")
    allowed_tools: List[str] = Field(..., description="List of tool slugs registered for this agent")
    max_steps: int = Field(default=15, description="Max ReAct iterations before auto-termination")
    token_budget: int = Field(default=30000, description="Hard token ceiling per run")
    approval_required_tools: List[str] = Field(
        default_factory=list, 
        description="Tools triggering Human-in-the-Loop approval gate"
    )
```

---

## 3. ReAct Reasoning Loop Implementation

The classic ReAct pattern (`Reasoning + Acting`) interleaves reasoning traces with action execution:

```python
class AgentExecutionState(BaseModel):
    step_count: int = 0
    history: List[Dict[str, Any]] = []
    accumulated_tokens: int = 0
    status: str = "RUNNING"  # RUNNING, AWAITING_APPROVAL, COMPLETED, FAILED

async def execute_react_loop(
    agent_card: AgentCard,
    initial_user_prompt: str,
    llm_service,
    tool_executor
) -> Dict[str, Any]:
    state = AgentExecutionState()
    state.history.append({"role": "user", "content": initial_user_prompt})
    
    while state.step_count < agent_card.max_steps:
        state.step_count += 1
        
        # 1. Generate next step (Thought + Action Call)
        response = await llm_service.generate_step(
            system_prompt=build_system_prompt(agent_card),
            messages=state.history,
            tools=tool_executor.get_tool_schemas(agent_card.allowed_tools)
        )
        
        # 2. Check for completion or final answer
        if not response.tool_calls:
            state.status = "COMPLETED"
            return {"status": "SUCCESS", "result": response.text, "steps": state.step_count}
            
        # 3. Process Tool Calls
        for tool_call in response.tool_calls:
            tool_name = tool_call.name
            args = tool_call.arguments
            
            # 4. Check Approval Gate
            if tool_name in agent_card.approval_required_tools:
                state.status = "AWAITING_APPROVAL"
                return {
                    "status": "APPROVAL_REQUIRED",
                    "tool": tool_name,
                    "arguments": args,
                    "resume_token": generate_resume_token(state)
                }
                
            # 5. Execute Tool with Diagnostic Error Handling
            try:
                observation = await tool_executor.execute(tool_name, args)
            except Exception as e:
                observation = f"ERROR: Tool execution failed with message: {str(e)}. Please correct arguments or select an alternative tool."
                
            state.history.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(observation)})
            
    return {"status": "FAILED", "reason": "Max iterations reached without resolution"}
```

---

## 4. Tool Design Principles

1. **Strict Pydantic Input Schemas**: Never accept raw arbitrary dictionaries. Always define typed models with field descriptions.
2. **Actionable Error Diagnostics**: Return helpful, descriptive error messages to the model (e.g. `Invalid ISO8601 date: '2024-02-30'. Expected format YYYY-MM-DD.`) instead of raising uncaught tracebacks.
3. **Idempotency Keys**: Destructive actions (charges, applications, emails) must require an idempotency key to prevent accidental double-execution.
4. **Context Budgeting**: Tool outputs should be concise. If returning large datasets, paginate or provide summary mode to preserve agent context window.

---

## 5. Human-in-the-Loop (HITL) Approval Architecture

When an agent proposes an action with external side-effects (e.g. applying for a job, deleting a record, sending an external email, charging a card):

1. **State Serialization**: Serialize complete agent execution state to the database (`conversation_state`, `step_index`, `pending_tool_call`).
2. **Approval Request**: Emit an approval notification with structured diff / summary for the user.
3. **Resume Execution**: When approved via API:
   - Load serialized state.
   - Execute the approved tool call directly.
   - Append observation to history.
   - Resume the ReAct loop without restarting from step 0.

---

## 6. Testing & Deterministic Verification

1. **Mock Tool Environments**: Unit test agent decisions using mock tools that return canned responses to verify multi-hop reasoning.
2. **Trajectory Testing**: Record successful reasoning trajectories and assert that key intermediate tools were called in the expected sequence.
3. **Self-Healing Loop Detection**: Detect when an agent calls the exact same tool with the exact same arguments 3 times consecutively and inject a loop-break warning prompt.
