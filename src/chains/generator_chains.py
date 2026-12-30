"""Step 7: Specialized Roadmap Generation Chains (LCEL).

Creates 4 specialized generation chains mirroring the ReviewPulse reply chains:
1. broad_roadmap_chain    -> Multi-stage end-to-end roadmap (e.g., Data Science)
2. narrow_roadmap_chain   -> Focused, tightly scoped sprint roadmap (e.g., Pandas)
3. advanced_roadmap_chain -> Rigorous stage-wise research roadmap (e.g., RLHF, QEC)
4. clarification_chain    -> Helpful guidance when input is vague or ambiguous
"""

from __future__ import annotations

from typing import Any


def build_generator_chains(llm: Any, prompts: dict[str, Any], parsers: dict[str, Any]) -> dict[str, Any]:
    """Construct the 4 specialized generation chains."""
    broad_roadmap_chain = prompts["broad_roadmap"] | llm | parsers["roadmap_parser"]
    narrow_roadmap_chain = prompts["narrow_roadmap"] | llm | parsers["roadmap_parser"]
    advanced_roadmap_chain = prompts["advanced_roadmap"] | llm | parsers["roadmap_parser"]
    clarification_chain = prompts["clarification"] | llm | parsers["str_parser"]
    summary_polish_chain = prompts["summary_polish"] | llm | parsers["str_parser"]

    return {
        "broad_roadmap_chain": broad_roadmap_chain,
        "narrow_roadmap_chain": narrow_roadmap_chain,
        "advanced_roadmap_chain": advanced_roadmap_chain,
        "clarification_chain": clarification_chain,
        "summary_polish_chain": summary_polish_chain,
    }
