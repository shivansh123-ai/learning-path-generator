# Step 1: Problem Understanding — Learning Path Generator

## 1. What is the actual problem?
Learners frequently know the skill or topic they want to master (e.g., *Data Science*, *Pandas*, or *Quantum Error Correction*), but they do not know how to decompose it into logical, sequential stages. As a result, they jump randomly between tutorials, videos, and articles—wasting time and hitting prerequisite gaps.

## 2. Who is facing this problem?
- **Students and career switchers** entering broad domains like Data Science, Cloud Engineering, or Full-Stack Web Development.
- **Working professionals** trying to upskill quickly on a focused tool or library such as Pandas, Git Rebase, or SQL Window Functions.
- **Advanced learners and researchers** navigating complex frontier areas like RLHF, Quantum Error Correction, or Zero-Knowledge Proofs.
- **Mentors, bootcamps, and EdTech platforms** that repeatedly draft structured onboarding curricula for learners.

## 3. Why does this problem need to be solved?
- Reduces overwhelm and decision fatigue at the start of learning.
- Enforces prerequisite-first progression so learners do not skip foundational concepts.
- Tailors granularity appropriately: broad fields need multi-stage end-to-end tracks, while narrow tools need tight, focused sprints.
- Prevents unsafe, irrelevant, or nonsensical queries from consuming LLM compute or producing misleading roadmaps.

## 4. What solution are we proposing?
We built **PathForge AI — Learning Path Generator**, an end-to-end LLM workflow application that:
1. Validates every input with safety, spam, prompt-injection, and length guardrails.
2. Checks **Redis** cache to return repeated requests instantly.
3. Runs **4 parallel analysis chains** (Scope, Domain, Safety/Relevance, Prerequisites) using LangChain's `RunnableParallel`.
4. Uses **conditional routing** (`RunnableBranch`) to pick the right specialized generator chain (Broad, Narrow, Advanced, or Clarification).
5. Produces both the **exact required JSON schema** and an actionable **Learning Plan Ticket** (with track assignment, stage milestones, estimated duration, and human-review flag).
6. Validates outputs strictly with Pydantic v2 + secret/refusal-leak guardrails.
7. Logs every trace and latency/token metric to **Langfuse**.
8. Exposes the complete system through a polished 5-tab **Gradio 5 Studio UI**.

## 5. Where can AI or an LLM help?
- **Scope classification**: Distinguishing whether an arbitrary user phrase is a broad discipline, narrow tool, advanced frontier topic, or vague request.
- **Prerequisite discovery**: Inferring the logical concepts needed *before* starting the target skill.
- **Structured curriculum sequencing**: Generating ordered stages and tightly scoped, non-redundant key topics grounded in the input.
- **Clear goal synthesis**: Summarizing the progression from first topic to mastery in 1–2 concise sentences.
- **Multilingual / informal normalization**: Handling natural inputs including Hinglish phrases (e.g., *"Mujhe Python aur Machine Learning seekhna hai basic se"*).

## 6. What is the expected output of the application?

### Core Required JSON Schema
```json
{
  "learning_stages": ["Beginner", "Intermediate", "Advanced"],
  "key_topics": [
    "Python programming",
    "Statistics",
    "Data visualization",
    "Machine learning",
    "Model evaluation"
  ],
  "learning_goal_summary": "The roadmap introduces the learner to programming and statistics first, then progresses toward machine learning concepts and applied model building."
}
```

### Additional Production Outputs (UI & Business Value)
- Visual stage-by-stage timeline with topic chips and recommended prerequisites
- Structured **Learning Plan Ticket** (ID, assigned track, priority depth, estimated weeks, human-review flag)
- Guardrail diagnostics (input & output PASS/BLOCK verdicts + triggered rules)
- Cache status (`HIT`/`MISS`), latency, estimated tokens, and trace ID
- Downloadable JSON & Markdown study plan exports
