---
name: prompt-engineering
description: Advanced prompt engineering methodologies, metaprompting, and automated prompt optimization. Covers Chain-of-Thought (CoT), Directional Stimulus, Least-to-Most decomposition, Tree-of-Thoughts (ToT), DSPy programmatic prompt tuning (MIPROv2/BootstrapFewShot), XML/JSON structural formatting, and negative constraint hardening. Use when authoring high-precision prompts, building evaluation rubrics, or optimizing model reasoning accuracy.
---

# Advanced Prompt Engineering & Metaprompting Guide

## 1. Overview & Modern Prompt Engineering Paradigms

Prompt engineering has evolved from intuitive text phrasing into a rigorous optimization discipline. Modern prompt engineering treats the prompt as **declarative source code** that guides the attention weights and latent space trajectories of foundation models.

---

## 2. Advanced Reasoning Architectures

### 2.1 Chain-of-Thought (CoT) & Zero-Shot CoT
- **Standard CoT**: Providing input-reasoning-output triplets in few-shot demonstrations primes the model to generate intermediate reasoning tokens before generating conclusions.
- **Zero-Shot CoT**: Appending elicitation phrases (e.g. `"Let's think step by step, evaluating edge cases and constraints first"`) significantly boosts reasoning on arithmetic, symbolic logic, and architectural design.

### 2.2 Directional Stimulus Prompting (DSP)
Provides explicit directional hints (keywords, constraints, structural anchor points) to guide the LLM's generation without dictating the full text:

```markdown
<user_goal>
Explain how database sharding works.
</user_goal>
<directional_hints>
Include: Consistent hashing, virtual nodes, shard keys, rebalancing overhead, cross-shard joins.
Tone: Senior Staff Architect.
Format: 3-layer technical breakdown with markdown diagrams.
</directional_hints>
```

### 2.3 Least-to-Most Decomposition
Breaks complex multi-step problems into sub-problems solved sequentially:
1. Sub-problem 1: Extract all hard technical skills from Job Description.
2. Sub-problem 2: Compare extracted skills with candidate's work history.
3. Sub-problem 3: Synthesize bullet points addressing missing requirements using the XYZ formula.

---

## 3. Structural Prompt Architecture (XML & Markdown Demarcation)

Frontier models (Claude 3.5/3.7, GPT-4o) are heavily fine-tuned on XML and Markdown tags. Structured tags prevent prompt injection and improve parse reliability:

```markdown
<system_identity>
You are an expert ATS optimization engineer and distributed systems architect.
</system_identity>

<operational_constraints>
1. NEVER invent employers, job titles, or degrees not present in the input.
2. Format all metric improvements strictly using the XYZ formula: Accomplished [X] measured by [Y] by doing [Z].
3. Adhere strictly to the requested JSON schema; do not output conversational preamble.
</operational_constraints>

<context>
{context_payload}
</context>

<scratchpad>
<!-- The model is instructed to output its internal chain of reasoning here -->
</scratchpad>

<output_payload>
<!-- Final deterministic JSON output -->
</output_payload>
```

---

## 4. Automated Prompt Optimization with DSPy

Instead of manually tweaking strings, **DSPy (Declarative Self-improving Python)** treats prompts as parameterized programs that can be automatically tuned against metric optimizers:

```python
import dspy

# 1. Define Typed Signature
class OptimizeResumeBullet(dspy.Signature):
    raw_bullet = dspy.InputField(desc="Original draft bullet point")
    job_context = dspy.InputField(desc="Target job title and required competencies")
    optimized_bullet = dspy.OutputField(desc="XYZ formatted bullet point with action verb and metric")

# 2. Define Module
class BulletOptimizerModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.prog = dspy.ChainOfThought(OptimizeResumeBullet)

    def forward(self, raw_bullet, job_context):
        return self.prog(raw_bullet=raw_bullet, job_context=job_context)

# 3. Teleprompter Optimization (MIPROv2 / BootstrapFewShot)
# MIPROv2 searches over candidate instruction prompts and optimal few-shot demonstration subsets
teleprompter = dspy.MIPROv2(
    metric=ats_bullet_metric_scorer, 
    auto="medium",
    num_candidates=10
)
optimized_program = teleprompter.compile(BulletOptimizerModule(), trainset=train_dataset)
```

---

## 5. Metaprompting & Prompt Hardening

**Metaprompting** uses an advanced LLM (e.g. Claude 3.7 or GPT-4o) to generate, stress-test, and harden prompts:

### Metaprompting Recipe:
1. **Define Objective**: Specify user intent, edge cases, failure modes, and required output format.
2. **Generate Candidate Prompt**: Have the meta-model write a detailed system prompt with XML delimiters.
3. **Red-Team Simulation**: Pass adversarial inputs to probe whether the candidate prompt leaks system tokens, hallucinates, or breaks JSON formatting.
4. **Iterative Refinement**: Feed failures back to the meta-model to inject specific boundary constraints and few-shot negative demonstrations.
