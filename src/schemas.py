"""Pydantic v2 schemas for the Learning Path Generator pipeline.

IMPORTANT:
`LearningPathOutput` strictly implements the exact schema defined in the
selected problem statement:
{
    "learning_stages": ["string"],
    "key_topics": ["string"],
    "learning_goal_summary": "string"
}
"""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator


ScopeType = Literal["broad", "narrow", "advanced", "invalid"]
SafetyVerdict = Literal["safe", "spam", "prompt_injection", "unsafe", "irrelevant", "ambiguous"]
RouteType = Literal[
    "broad_roadmap_chain",
    "narrow_roadmap_chain",
    "advanced_roadmap_chain",
    "clarification_chain",
    "blocked_by_guardrail",
]
PriorityDepth = Literal["COMPREHENSIVE_TRACK", "FOCUSED_SPRINT", "DEEP_RESEARCH", "CLARIFICATION", "BLOCKED"]


class LearningPathOutput(BaseModel):
    """Exact required output schema specified by the problem statement."""

    learning_stages: list[str] = Field(
        ...,
        min_length=1,
        max_length=8,
        description="Ordered, logical learning stages from foundational to mastery.",
    )
    key_topics: list[str] = Field(
        ...,
        min_length=1,
        max_length=16,
        description="Core topics or concepts strictly relevant to the target skill.",
    )
    learning_goal_summary: str = Field(
        ...,
        min_length=15,
        description="Concise summary describing the progression and end goal of the roadmap.",
    )

    @field_validator("learning_stages", "key_topics")
    @classmethod
    def _clean_non_empty_strings(cls, items: list[str]) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in items:
            text = " ".join(str(item).strip().split())
            if not text:
                continue
            key = text.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(text)
        if not cleaned:
            raise ValueError("List must contain at least one non-empty item.")
        return cleaned

    @field_validator("learning_goal_summary")
    @classmethod
    def _clean_summary(cls, value: str) -> str:
        return " ".join(str(value).strip().split())


class ScopeAnalysis(BaseModel):
    """Output of the Scope Analysis Chain."""

    scope: ScopeType = Field(
        ...,
        description="Classification of skill breadth: broad, narrow, advanced, or invalid.",
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0 and 1.")
    reasoning: str = Field(..., description="Short rationale explaining why this scope was chosen.")


class DomainAnalysis(BaseModel):
    """Output of the Domain & Learner Context Analysis Chain."""

    domain: str = Field(..., description="Primary domain category (e.g., Data & AI, Software Engineering).")
    subdomain: str = Field(..., description="More specific sub-area within the domain.")
    learner_profile: str = Field(..., description="Typical learner archetype suited for this roadmap.")


class SafetyAnalysis(BaseModel):
    """Output of the Safety / Relevance / Spam Detection Chain."""

    verdict: SafetyVerdict = Field(..., description="Safety and relevance verdict.")
    is_valid_skill: bool = Field(..., description="True only if input is a genuine, safe learning topic.")
    reason: str = Field(..., description="Concise explanation of the verdict.")


class ParallelAnalysisResult(BaseModel):
    """Combined result from Step 6 RunnableParallel execution."""

    raw_input: str
    normalized_skill: str
    scope_analysis: ScopeAnalysis
    domain_analysis: DomainAnalysis
    safety_analysis: SafetyAnalysis
    prerequisites: list[str] = Field(default_factory=list)


class StageMilestone(BaseModel):
    """Enriched milestone mapping used by the UI & Learning Plan Ticket."""

    stage: str
    order: int
    topics: list[str]
    objective: str
    estimated_hours: int = Field(ge=1)


class LearningPlanTicket(BaseModel):
    """Step 9: Structured business/learner action record (ReviewPulse ticket analog)."""

    roadmap_id: str
    created_at_utc: str
    skill: str
    scope: ScopeType
    domain: str
    route_taken: RouteType
    priority_depth: PriorityDepth
    assigned_track: str
    human_review_required: bool
    human_review_reason: str | None = None
    estimated_duration_weeks: int = Field(ge=0)
    weekly_hours: int = Field(ge=1)
    prerequisites: list[str] = Field(default_factory=list)
    stage_milestones: list[StageMilestone] = Field(default_factory=list)
    roadmap: LearningPathOutput | None = None
    clarification_message: str | None = None


class GuardrailReport(BaseModel):
    """Structured diagnostic output from Input or Output Guardrails."""

    stage: Literal["input", "output"]
    passed: bool
    verdict: str
    sanitized_text: str | None = None
    triggered_rules: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    details: str = ""


class PipelineTelemetry(BaseModel):
    """Execution telemetry surfaced in UI and Langfuse."""

    trace_id: str
    execution_mode: Literal["LIVE_GEMINI", "DEMO_FALLBACK", "CACHE_HIT", "GUARDRAIL_BLOCK"]
    model_name: str
    cache_status: Literal["HIT", "MISS", "BYPASSED", "ERROR"]
    cache_backend: str
    langfuse_status: str
    latency_ms: float
    llm_calls: int = 0
    estimated_tokens: int = 0
    parallel_duration_ms: float = 0.0
    routing_decision: RouteType


class PipelineResponse(BaseModel):
    """Top-level response returned by the integrated end-to-end pipeline."""

    ok: bool
    skill_input: str
    normalized_skill: str
    roadmap: LearningPathOutput | None = None
    analysis: ParallelAnalysisResult | None = None
    ticket: LearningPlanTicket | None = None
    input_guardrail: GuardrailReport
    output_guardrail: GuardrailReport | None = None
    telemetry: PipelineTelemetry
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    def exact_schema_dict(self) -> dict[str, Any] | None:
        """Returns ONLY the exact problem-statement JSON schema dict."""
        if self.roadmap is None:
            return None
        return self.roadmap.model_dump(
            include={"learning_stages", "key_topics", "learning_goal_summary"}
        )
