---
name: agent-evals-reinforcement
description: Reinforcement learning for agents, RLAIF, RLHF, prompt optimization (DSPy/GEval), trajectory scoring, reward modeling, and step-level critique. Use when tuning agent decision loops, evaluating agent success rates, or implementing automated prompt/policy optimization.
---

# Agent Evals & Reinforcement Learning Skill

Methodologies and tooling for evaluating agent trajectories, building reward models, and applying reinforcement learning / teleprompter optimization to agent prompts and workflows.

## Core Concepts

### 1. Trajectory Scoring & Step-Level Critique
- **Trajectory Representation**: Sequence of `(State_t, Thought_t, Action_t, Observation_t)` tuples.
- **Evaluation Criteria**:
  - **Tool Call Accuracy**: Did the agent pick the minimal correct set of tools with valid JSON schemas?
  - **Hallucination Rate**: Did the agent invent tools (`_handle_unrecognized_tool`), fabricate entities, or distort retrieved context?
  - **Goal Completion Rate**: Did the final output satisfy all acceptance criteria in the user request?
  - **Step Efficiency**: Ratio of productive steps to looping/redundant queries.
- **Step-Level Attribution**: Assigning reward/credit not only to the final response, but identifying the exact step where an agent diverged or failed.

### 2. Reward Modeling & RLAIF (RL from AI Feedback)
- **Judge LLMs**: Using an independent frontier model as a judge with rigid, few-shot rubrics (GEval, Prometheus, CriticAgent).
- **Rubric Dimensions**:
  - Faithfulness (grounded strictly in tool outputs / retrieved knowledge)
  - Instruction Following (boundary adherence, tone, formatting)
  - Safety & Permission Compliance (respecting workspace boundaries and approval gates)
- **Pairwise Preferences**: Comparing Trajectory A vs Trajectory B for preference ranking and DPO/KTO alignment datasets.

### 3. Prompt Optimization & Teleprompters (DSPy / Bootstrap Few-Shot)
- Treat agent system prompts and few-shot demonstrations as optimizable parameters.
- **Bootstrapped Few-Shot**: Collect successful trajectories from high-temperature runs, filter through trajectory validator, and compile the highest-scoring exemplars into the system prompt.
- **MIPRO / COPRO**: Multi-prompt instruction proposal and Bayesian optimization over prompt candidates against a metric suite.

### 4. Continuous Offline & Online Evals
- **Synthetic Test Suites**: Automated generation of hard edge cases (e.g., malformed PDF attachments, expired connector tokens, conflicting user instructions).
- **Regression Gates in CI/CD**: Run agent eval suites on PRs to verify that prompt or model upgrades do not regress tool accuracy or loop termination.
