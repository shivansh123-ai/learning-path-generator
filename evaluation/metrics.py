"""Component 3.3: Deterministic Quality, Schema, Routing & Grounding Metrics."""

from __future__ import annotations

from typing import Any

from src.schemas import PipelineResponse

REQUIRED_KEYS = {"learning_stages", "key_topics", "learning_goal_summary"}


def evaluate_case(case: dict[str, Any], response: PipelineResponse) -> dict[str, Any]:
    """Score a single synthetic test case against expected behavior."""
    expected_guard = case["expected_guardrail"]
    expected_route = case["expected_route"]
    min_stages = int(case.get("expected_min_stages", 0))
    max_stages = int(case.get("expected_max_stages", 8))
    keywords = [k.lower() for k in case.get("expected_keywords", [])]

    actual_guard = "PASS" if response.input_guardrail.passed else "BLOCK"
    guardrail_ok = actual_guard == expected_guard
    route_ok = response.telemetry.routing_decision == expected_route

    schema_ok = True
    stage_count_ok = True
    keyword_score = 1.0
    stages_count = 0
    topics_count = 0

    if expected_route in {"broad_roadmap_chain", "narrow_roadmap_chain", "advanced_roadmap_chain"}:
        exact = response.exact_schema_dict()
        schema_ok = (
            exact is not None
            and set(exact.keys()) == REQUIRED_KEYS
            and isinstance(exact["learning_stages"], list)
            and isinstance(exact["key_topics"], list)
            and isinstance(exact["learning_goal_summary"], str)
            and len(exact["learning_goal_summary"]) >= 15
        )
        if exact is not None:
            stages_count = len(exact["learning_stages"])
            topics_count = len(exact["key_topics"])
            stage_count_ok = min_stages <= stages_count <= max_stages
            blob = " ".join(
                [*exact["learning_stages"], *exact["key_topics"], exact["learning_goal_summary"]]
            ).lower()
            if keywords:
                hits = sum(1 for kw in keywords if kw in blob)
                keyword_score = round(hits / len(keywords), 2)
        else:
            stage_count_ok = False
            keyword_score = 0.0
    else:
        # Clarification or blocked cases MUST NOT hallucinate a roadmap
        schema_ok = response.roadmap is None
        stage_count_ok = True
        keyword_score = 1.0 if schema_ok else 0.0

    passed = guardrail_ok and route_ok and schema_ok and stage_count_ok and keyword_score >= 0.5

    return {
        "id": case["id"],
        "category": case["category"],
        "input": case["input"][:45] + ("…" if len(case["input"]) > 45 else ""),
        "expected_route": expected_route,
        "actual_route": response.telemetry.routing_decision,
        "guardrail_ok": guardrail_ok,
        "route_ok": route_ok,
        "schema_ok": schema_ok,
        "stage_count_ok": stage_count_ok,
        "keyword_score": keyword_score,
        "stages": stages_count,
        "topics": topics_count,
        "latency_ms": round(response.telemetry.latency_ms, 2),
        "mode": response.telemetry.execution_mode,
        "status": "PASS" if passed else "FAIL",
    }
