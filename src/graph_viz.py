"""Grandalf ASCII & Mermaid workflow visualization helpers."""

from __future__ import annotations

import importlib.util

from src.llm_config import get_chat_model

ASCII_WORKFLOW_DIAGRAM = r"""
                      +-----------------------------------+
                      |   User Input (Target Skill)       |
                      +-----------------+-----------------+
                                        |
                                        v
                      +-----------------------------------+
                      |  Input Guardrails (Safety/Spam/   |
                      |  Prompt Injection / Length / PII) |
                      +-----------------+-----------------+
                                        |
                        +---------------+---------------+
                        | (blocked)                     | (safe)
                        v                               v
            +-----------------------+       +-----------------------+
            |  Guardrail Rejection  |       |  Redis Cache Lookup   |
            |  & Langfuse Trace     |       |  (TTL + SHA-256 Key)  |
            +-----------------------+       +-----------+-----------+
                                                        |
                                        +---------------+---------------+
                                        | (HIT)                         | (MISS)
                                        v                               v
                            +-----------------------+   +-------------------------------+
                            |  Return Cached Result |   | RunnableParallel (Step 6)     |
                            |  (~1 ms, 0 LLM calls) |   |  + Scope Chain (Pydantic)     |
                            +-----------------------+   |  + Domain Chain (Pydantic)    |
                                                        |  + Safety Chain (Pydantic)    |
                                                        |  + Prereq Chain (CSV Parser)  |
                                                        |  + RunnablePassthrough        |
                                                        +---------------+---------------+
                                                                        |
                                                                        v
                                                        +-------------------------------+
                                                        | RunnableBranch (Step 8)       |
                                                        |  invalid -> Clarification     |
                                                        |  advanced-> Advanced Chain    |
                                                        |  narrow  -> Narrow Chain      |
                                                        |  broad   -> Broad Chain       |
                                                        +---------------+---------------+
                                                                        |
                                                                        v
                                                        +-------------------------------+
                                                        | Output Guardrails (Schema,    |
                                                        | Secrets, Bounds, Grounding)   |
                                                        +---------------+---------------+
                                                                        |
                                                                        v
                                                        +-------------------------------+
                                                        | Learning Plan Ticket Builder  |
                                                        | (Step 9: Milestones + Track)  |
                                                        +---------------+---------------+
                                                                        |
                                                                        v
                                                        +-------------------------------+
                                                        | Langfuse Trace + Redis Store  |
                                                        | -> Exact JSON + Gradio Studio |
                                                        +-------------------------------+
""".strip()


MERMAID_WORKFLOW_DIAGRAM = """flowchart TD
    A[User Input: Target Skill] --> B[Input Guardrails]
    B -->|Blocked| X[Guardrail Rejection + Trace]
    B -->|Pass| C{Redis Cache Lookup}
    C -->|HIT| D[Return Cached Roadmap]
    C -->|MISS| E[RunnableParallel Analysis]
    E --> E1[Scope Chain]
    E --> E2[Domain Chain]
    E --> E3[Safety Chain]
    E --> E4[Prerequisites Chain]
    E1 & E2 & E3 & E4 --> F{RunnableBranch Router}
    F -->|Invalid / Ambiguous| G1[Clarification Chain]
    F -->|Advanced| G2[Advanced Roadmap Chain]
    F -->|Narrow| G3[Narrow Roadmap Chain]
    F -->|Broad| G4[Broad Roadmap Chain]
    G1 & G2 & G3 & G4 --> H[Output Guardrails]
    H --> I[Step 9: Learning Plan Ticket]
    I --> J[Langfuse Trace + Redis Write]
    J --> K[Gradio Studio UI + Exact JSON]
"""


def get_pipeline_ascii_graph() -> str:
    """Return live Grandalf LCEL graph when available, else static blueprint."""
    if importlib.util.find_spec("grandalf") is not None:
        llm = get_chat_model()
        if llm is not None:
            try:
                from src.workflow import build_lcel_components

                components = build_lcel_components(llm)
                return components["full_chain"].get_graph().draw_ascii()
            except Exception:
                pass
    return ASCII_WORKFLOW_DIAGRAM
