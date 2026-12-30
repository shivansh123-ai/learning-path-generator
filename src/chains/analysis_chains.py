"""Step 5: Individual Analysis Chains (LCEL).

Breaks the main problem into 4 focused, independent analysis tasks mirroring
the ReviewPulse reference architecture:
1. scope_chain         -> Broad / Narrow / Advanced / Invalid classification
2. domain_chain        -> Domain, subdomain, and typical learner profile
3. safety_chain        -> Safe / Spam / Prompt Injection / Unsafe / Irrelevant / Ambiguous
4. prerequisites_chain -> Essential prerequisite concepts (CommaSeparatedListOutputParser)
"""

from __future__ import annotations

from typing import Any


def build_analysis_chains(llm: Any, prompts: dict[str, Any], parsers: dict[str, Any]) -> dict[str, Any]:
    """Construct the 4 independent LCEL analysis chains."""
    scope_chain = prompts["scope"] | llm | parsers["scope_parser"]
    domain_chain = prompts["domain"] | llm | parsers["domain_parser"]
    safety_chain = prompts["safety"] | llm | parsers["safety_parser"]
    prerequisites_chain = prompts["prerequisites"] | llm | parsers["prerequisites_parser"]

    return {
        "scope_chain": scope_chain,
        "domain_chain": domain_chain,
        "safety_chain": safety_chain,
        "prerequisites_chain": prerequisites_chain,
    }
