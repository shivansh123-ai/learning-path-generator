"""Step 9: Structured Learning Plan & Action Ticket Builder.

Analogous to ReviewPulse's Support Ticket step: converts AI analysis +
generated roadmap into an actionable, structured business/learner record
with priority depth, assigned learning track, milestone schedule, estimated
study duration, and human-review flag.
"""

from __future__ import annotations

import math
import uuid
from datetime import datetime, timezone

from src.schemas import (
    LearningPathOutput,
    LearningPlanTicket,
    ParallelAnalysisResult,
    PriorityDepth,
    RouteType,
    StageMilestone,
)

# Hours baseline per stage depending on scope depth
_STAGE_HOURS_BY_SCOPE = {
    "broad": 20,
    "narrow": 8,
    "advanced": 24,
    "invalid": 0,
}

_STAGE_OBJECTIVES = [
    "Build foundational intuition, terminology, and setup.",
    "Develop core practical competence through guided exercises.",
    "Apply concepts to real-world scenarios, patterns, and workflows.",
    "Master optimization, evaluation, trade-offs, and system design.",
    "Consolidate mastery with capstone integration and frontier topics.",
]


def _distribute_topics(stages: list[str], topics: list[str]) -> list[list[str]]:
    """Evenly distribute ordered key topics across ordered stages."""
    n_stages = max(len(stages), 1)
    buckets: list[list[str]] = [[] for _ in range(n_stages)]
    for idx, topic in enumerate(topics):
        # Preserve sequential ordering so earlier topics land in earlier stages
        bucket_idx = min(n_stages - 1, math.floor((idx * n_stages) / max(len(topics), 1)))
        buckets[bucket_idx].append(topic)
    return buckets


def build_learning_plan_ticket(
    *,
    skill: str,
    analysis: ParallelAnalysisResult,
    route_taken: RouteType,
    weekly_hours: int,
    roadmap: LearningPathOutput | None = None,
    clarification_message: str | None = None,
) -> LearningPlanTicket:
    """Create a structured LearningPlanTicket from analysis and generated output."""
    roadmap_id = f"LPG-{uuid.uuid4().hex[:8].upper()}"
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    safe_weekly = max(1, int(weekly_hours))

    scope = analysis.scope_analysis.scope
    verdict = analysis.safety_analysis.verdict
    domain = analysis.domain_analysis.domain

    if route_taken == "blocked_by_guardrail":
        priority: PriorityDepth = "BLOCKED"
        assigned_track = "Safety & Policy Filter"
        human_review = verdict in {"unsafe", "prompt_injection"}
        review_reason = (
            f"Flagged by safety guardrail ({verdict}): {analysis.safety_analysis.reason}"
            if human_review
            else None
        )
        return LearningPlanTicket(
            roadmap_id=roadmap_id,
            created_at_utc=created_at,
            skill=skill,
            scope="invalid",
            domain="Blocked / Out of Scope",
            route_taken=route_taken,
            priority_depth=priority,
            assigned_track=assigned_track,
            human_review_required=human_review,
            human_review_reason=review_reason,
            estimated_duration_weeks=0,
            weekly_hours=safe_weekly,
            prerequisites=[],
            stage_milestones=[],
            roadmap=None,
            clarification_message=clarification_message,
        )

    if route_taken == "clarification_chain" or roadmap is None:
        return LearningPlanTicket(
            roadmap_id=roadmap_id,
            created_at_utc=created_at,
            skill=skill,
            scope="invalid",
            domain=domain,
            route_taken="clarification_chain",
            priority_depth="CLARIFICATION",
            assigned_track="Learner Intake Desk",
            human_review_required=True,
            human_review_reason="Input too ambiguous to generate a reliable structured roadmap.",
            estimated_duration_weeks=0,
            weekly_hours=safe_weekly,
            prerequisites=[],
            stage_milestones=[],
            roadmap=None,
            clarification_message=clarification_message,
        )

    if scope == "advanced":
        priority = "DEEP_RESEARCH"
        assigned_track = f"{domain} — Research & Mastery Track"
    elif scope == "narrow":
        priority = "FOCUSED_SPRINT"
        assigned_track = f"{domain} — Focused Skill Sprint"
    else:
        priority = "COMPREHENSIVE_TRACK"
        assigned_track = f"{domain} — End-to-End Track"

    # Human review recommended if scope confidence is low or skill came in non-standard phrasing
    human_review = analysis.scope_analysis.confidence < 0.72
    review_reason = (
        f"Low scope confidence ({analysis.scope_analysis.confidence:.2f}); mentor review suggested."
        if human_review
        else None
    )

    topic_buckets = _distribute_topics(roadmap.learning_stages, roadmap.key_topics)
    base_hours = _STAGE_HOURS_BY_SCOPE.get(scope, 14)

    milestones: list[StageMilestone] = []
    total_hours = 0
    for idx, stage_name in enumerate(roadmap.learning_stages):
        est_hours = max(4, int(round(base_hours * (0.8 + 0.15 * idx))))
        total_hours += est_hours
        objective = _STAGE_OBJECTIVES[min(idx, len(_STAGE_OBJECTIVES) - 1)]
        milestones.append(
            StageMilestone(
                stage=stage_name,
                order=idx + 1,
                topics=topic_buckets[idx],
                objective=objective,
                estimated_hours=est_hours,
            )
        )

    est_weeks = max(1, math.ceil(total_hours / safe_weekly))

    return LearningPlanTicket(
        roadmap_id=roadmap_id,
        created_at_utc=created_at,
        skill=skill,
        scope=scope,
        domain=domain,
        route_taken=route_taken,
        priority_depth=priority,
        assigned_track=assigned_track,
        human_review_required=human_review,
        human_review_reason=review_reason,
        estimated_duration_weeks=est_weeks,
        weekly_hours=safe_weekly,
        prerequisites=analysis.prerequisites,
        stage_milestones=milestones,
        roadmap=roadmap,
        clarification_message=None,
    )
