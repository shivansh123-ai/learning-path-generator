"""Steps 6, 8, and 10: Complete Integrated End-to-End Pipeline.

Pipeline execution order:
  1. Input Guardrail validation & sanitization (Component 3.5)
  2. Cache Lookup — Redis / In-Memory TTL fallback (Component 3.4)
  3. Parallel Analysis via `RunnableParallel` + `RunnablePassthrough` (Step 6)
  4. Conditional Routing via `RunnableBranch` (Step 8)
       - Invalid / Unsafe / Ambiguous -> Clarification / Block (no fake roadmap)
       - Advanced -> advanced_roadmap_chain
       - Narrow   -> narrow_roadmap_chain
       - Broad    -> broad_roadmap_chain
  5. Structured Action Ticket / Learning Plan Builder (Step 9)
  6. Output Guardrail strict schema + safety check (Component 3.5)
  7. Langfuse Observability Trace Finalization (Component 3.2)
  8. Cache Store (Component 3.4)
"""

from __future__ import annotations

import time
from typing import Any

from config.settings import settings
from src.cache import roadmap_cache
from src.chains.analysis_chains import build_analysis_chains
from src.chains.generator_chains import build_generator_chains
from src.chains.plan_builder import build_learning_plan_ticket
from src.fallback_engine import simulate_parallel_analysis, simulate_roadmap_generation
from src.guardrails import validate_input, validate_output
from src.llm_config import get_chat_model, get_llm_status
from src.observability import estimate_tokens, observability
from src.prompts import build_parsers, build_prompt_templates
from src.schemas import (
    LearningPathOutput,
    ParallelAnalysisResult,
    PipelineResponse,
    PipelineTelemetry,
    RouteType,
)


# ---------------------------------------------------------------------------
# LCEL Graph Builder (Steps 6 + 8 — live Gemini execution path)
# ---------------------------------------------------------------------------

def build_lcel_components(llm: Any) -> dict[str, Any]:
    """Assemble the real LangChain RunnableParallel & RunnableBranch graph."""
    from langchain_core.runnables import RunnableBranch, RunnableLambda, RunnableParallel, RunnablePassthrough

    parsers = build_parsers()
    prompts = build_prompt_templates(parsers)
    analysis_chains = build_analysis_chains(llm, prompts, parsers)
    gen_chains = build_generator_chains(llm, prompts, parsers)

    # Step 6: Execute 4 analysis tasks in parallel while retaining original input
    parallel_analysis = RunnableParallel(
        passthrough=RunnablePassthrough(),
        scope_analysis=analysis_chains["scope_chain"],
        domain_analysis=analysis_chains["domain_chain"],
        safety_analysis=analysis_chains["safety_chain"],
        prerequisites=analysis_chains["prerequisites_chain"],
    )

    def _prepare_gen_input(bundle: dict[str, Any]) -> dict[str, Any]:
        orig = bundle["passthrough"]
        return {
            "skill": orig["skill"],
            "current_level": orig["current_level"],
            "weekly_hours": orig["weekly_hours"],
            "goal_note": orig["goal_note"] or "General mastery",
            "domain": bundle["domain_analysis"].domain,
            "prerequisites": ", ".join(bundle["prerequisites"]) or "None",
            "issue": bundle["safety_analysis"].reason,
        }

    # Step 8: Conditional routing using RunnableBranch
    def _is_invalid_or_unsafe(x: dict[str, Any]) -> bool:
        return (not x["safety_analysis"].is_valid_skill) or x["scope_analysis"].scope == "invalid"

    def _is_advanced(x: dict[str, Any]) -> bool:
        return x["scope_analysis"].scope == "advanced"

    def _is_narrow(x: dict[str, Any]) -> bool:
        return x["scope_analysis"].scope == "narrow"

    def _wrap_result(route: RouteType, is_clarification: bool = False):
        def _runner(output: Any) -> dict[str, Any]:
            if is_clarification:
                return {"route_taken": route, "roadmap": None, "clarification": str(output)}
            return {"route_taken": route, "roadmap": output, "clarification": None}

        return RunnableLambda(_runner)

    router_branch = RunnableBranch(
        (
            _is_invalid_or_unsafe,
            RunnableLambda(_prepare_gen_input)
            | gen_chains["clarification_chain"]
            | _wrap_result("clarification_chain", is_clarification=True),
        ),
        (
            _is_advanced,
            RunnableLambda(_prepare_gen_input)
            | gen_chains["advanced_roadmap_chain"]
            | _wrap_result("advanced_roadmap_chain"),
        ),
        (
            _is_narrow,
            RunnableLambda(_prepare_gen_input)
            | gen_chains["narrow_roadmap_chain"]
            | _wrap_result("narrow_roadmap_chain"),
        ),
        RunnableLambda(_prepare_gen_input)
        | gen_chains["broad_roadmap_chain"]
        | _wrap_result("broad_roadmap_chain"),
    )

    return {
        "parallel_analysis": parallel_analysis,
        "router_branch": router_branch,
        "full_chain": parallel_analysis
        | RunnableParallel(analysis_bundle=RunnablePassthrough(), routed=router_branch),
    }


def _select_demo_route(analysis: ParallelAnalysisResult) -> RouteType:
    """Equivalent conditional routing rule used in DEMO_FALLBACK mode."""
    if (not analysis.safety_analysis.is_valid_skill) or analysis.scope_analysis.scope == "invalid":
        return "clarification_chain"
    if analysis.scope_analysis.scope == "advanced":
        return "advanced_roadmap_chain"
    if analysis.scope_analysis.scope == "narrow":
        return "narrow_roadmap_chain"
    return "broad_roadmap_chain"


# ---------------------------------------------------------------------------
# Step 10: Public End-to-End Pipeline Runner
# ---------------------------------------------------------------------------

def run_learning_path_pipeline(
    skill_input: str,
    *,
    current_level: str = "Beginner",
    weekly_hours: int = 6,
    goal_note: str = "",
    use_cache: bool = True,
    force_demo: bool = False,
) -> PipelineResponse:
    """Execute the full Learning Path Generator pipeline from a single input."""
    llm_status = get_llm_status()
    effective_mode = "DEMO_FALLBACK" if force_demo else llm_status["mode"]
    trace = observability.start_trace(skill_input=skill_input or "", mode=effective_mode)

    # ── 1. Input Guardrail ──────────────────────────────────────────────────
    t0 = time.perf_counter()
    in_guard = validate_input(skill_input)
    trace.record_span(
        "input_guardrail",
        (time.perf_counter() - t0) * 1000,
        status="ok" if in_guard.passed else "blocked",
        metadata={"verdict": in_guard.verdict, "rules": in_guard.triggered_rules},
    )

    if not in_guard.passed:
        total_ms = trace.finalize(
            route="blocked_by_guardrail",
            cache_status="BYPASSED",
            guardrail_status=f"BLOCK_INPUT:{in_guard.verdict}",
            execution_mode="GUARDRAIL_BLOCK",
            estimated_tokens=0,
            output_summary={"blocked": True, "reason": in_guard.details},
        )
        return PipelineResponse(
            ok=False,
            skill_input=skill_input or "",
            normalized_skill=in_guard.sanitized_text or "",
            roadmap=None,
            analysis=None,
            ticket=None,
            input_guardrail=in_guard,
            output_guardrail=None,
            telemetry=PipelineTelemetry(
                trace_id=trace.trace_id,
                execution_mode="GUARDRAIL_BLOCK",
                model_name=llm_status["model_name"],
                cache_status="BYPASSED",
                cache_backend=roadmap_cache.backend_name,
                langfuse_status=observability.status_label,
                latency_ms=total_ms,
                llm_calls=0,
                estimated_tokens=0,
                routing_decision="blocked_by_guardrail",
            ),
            error=in_guard.details,
        )

    clean_skill = in_guard.sanitized_text or skill_input.strip()

    # ── 2. Redis Cache Lookup ───────────────────────────────────────────────
    cache_key = roadmap_cache.make_key(
        normalized_skill=clean_skill,
        current_level=current_level,
        weekly_hours=weekly_hours,
        goal_note=goal_note,
        mode=effective_mode,
    )
    cache_status: str = "BYPASSED"
    if use_cache and settings.enable_cache:
        t_c = time.perf_counter()
        cached_payload = roadmap_cache.get(cache_key)
        c_ms = (time.perf_counter() - t_c) * 1000
        if cached_payload is not None:
            trace.record_span("cache_lookup", c_ms, status="hit", metadata={"key": cache_key})
            cached_resp = PipelineResponse.model_validate(cached_payload)
            total_ms = trace.finalize(
                route=cached_resp.telemetry.routing_decision,
                cache_status="HIT",
                guardrail_status="PASS",
                execution_mode="CACHE_HIT",
                estimated_tokens=0,
                output_summary=cached_resp.exact_schema_dict(),
            )
            cached_resp.telemetry.trace_id = trace.trace_id
            cached_resp.telemetry.execution_mode = "CACHE_HIT"
            cached_resp.telemetry.cache_status = "HIT"
            cached_resp.telemetry.cache_backend = roadmap_cache.backend_name
            cached_resp.telemetry.langfuse_status = observability.status_label
            cached_resp.telemetry.latency_ms = total_ms
            cached_resp.telemetry.llm_calls = 0
            cached_resp.telemetry.estimated_tokens = 0
            return cached_resp
        cache_status = "MISS"
        trace.record_span("cache_lookup", c_ms, status="miss", metadata={"key": cache_key})

    # ── 3 & 4. Parallel Analysis + Conditional Routing ──────────────────────
    llm = None if force_demo else get_chat_model()
    llm_calls = 0
    parallel_ms = 0.0
    execution_mode = "DEMO_FALLBACK"
    analysis: ParallelAnalysisResult
    roadmap: LearningPathOutput | None = None
    clarification_msg: str | None = None
    route_taken: RouteType = "broad_roadmap_chain"
    fallback_notice: str | None = None

    if llm is not None:
        try:
            execution_mode = "LIVE_GEMINI"
            components = build_lcel_components(llm)
            t_p = time.perf_counter()
            payload = {
                "skill": clean_skill,
                "current_level": current_level,
                "weekly_hours": weekly_hours,
                "goal_note": goal_note,
            }
            bundle = components["parallel_analysis"].invoke(payload)
            parallel_ms = (time.perf_counter() - t_p) * 1000
            llm_calls += 4
            trace.record_span(
                "parallel_analysis",
                parallel_ms,
                status="ok",
                metadata={"scope": bundle["scope_analysis"].scope},
            )

            analysis = ParallelAnalysisResult(
                raw_input=clean_skill,
                normalized_skill=clean_skill,
                scope_analysis=bundle["scope_analysis"],
                domain_analysis=bundle["domain_analysis"],
                safety_analysis=bundle["safety_analysis"],
                prerequisites=bundle["prerequisites"],
            )

            t_r = time.perf_counter()
            routed = components["router_branch"].invoke(bundle)
            trace.record_span(
                "conditional_routing",
                (time.perf_counter() - t_r) * 1000,
                status="ok",
                metadata={"route_taken": routed["route_taken"]},
            )
            llm_calls += 1
            route_taken = routed["route_taken"]
            roadmap = routed["roadmap"]
            clarification_msg = routed["clarification"]

        except Exception as exc:
            # Fail transparently to local simulation and record the live error in trace
            execution_mode = "DEMO_FALLBACK"
            fallback_notice = f"Live Gemini call failed ({type(exc).__name__}: {exc}); fell back to demo mode."
            trace.record_span("live_gemini_error", 0.0, status="error", metadata={"error": str(exc)})
            t_p = time.perf_counter()
            analysis = simulate_parallel_analysis(clean_skill)
            parallel_ms = (time.perf_counter() - t_p) * 1000
            route_taken = _select_demo_route(analysis)
            roadmap, clarification_msg = simulate_roadmap_generation(
                analysis, current_level=current_level, weekly_hours=weekly_hours
            )
    else:
        t_p = time.perf_counter()
        analysis = simulate_parallel_analysis(clean_skill)
        parallel_ms = (time.perf_counter() - t_p) * 1000
        trace.record_span(
            "parallel_analysis_demo",
            parallel_ms,
            status="ok",
            metadata={"scope": analysis.scope_analysis.scope, "mode": "DEMO_FALLBACK"},
        )
        t_r = time.perf_counter()
        route_taken = _select_demo_route(analysis)
        roadmap, clarification_msg = simulate_roadmap_generation(
            analysis, current_level=current_level, weekly_hours=weekly_hours
        )
        trace.record_span(
            "conditional_routing_demo",
            (time.perf_counter() - t_r) * 1000,
            status="ok",
            metadata={"route_taken": route_taken},
        )

    # ── 5. Output Guardrail (only when a roadmap was generated) ─────────────
    out_guard = None
    if roadmap is not None:
        t_o = time.perf_counter()
        out_guard = validate_output(roadmap, skill=analysis.normalized_skill)
        trace.record_span(
            "output_guardrail",
            (time.perf_counter() - t_o) * 1000,
            status="ok" if out_guard.passed else "blocked",
            metadata={"verdict": out_guard.verdict, "warnings": out_guard.warnings},
        )
        if not out_guard.passed:
            ticket = build_learning_plan_ticket(
                skill=analysis.normalized_skill,
                analysis=analysis,
                route_taken="blocked_by_guardrail",
                weekly_hours=weekly_hours,
                roadmap=None,
                clarification_message=out_guard.details,
            )
            total_ms = trace.finalize(
                route="blocked_by_guardrail",
                cache_status=cache_status,
                guardrail_status=f"BLOCK_OUTPUT:{out_guard.verdict}",
                execution_mode="GUARDRAIL_BLOCK",
                estimated_tokens=estimate_tokens(clean_skill),
                error=out_guard.details,
            )
            return PipelineResponse(
                ok=False,
                skill_input=skill_input,
                normalized_skill=analysis.normalized_skill,
                roadmap=None,
                analysis=analysis,
                ticket=ticket,
                input_guardrail=in_guard,
                output_guardrail=out_guard,
                telemetry=PipelineTelemetry(
                    trace_id=trace.trace_id,
                    execution_mode="GUARDRAIL_BLOCK",
                    model_name=llm_status["model_name"],
                    cache_status=cache_status,  # type: ignore[arg-type]
                    cache_backend=roadmap_cache.backend_name,
                    langfuse_status=observability.status_label,
                    latency_ms=total_ms,
                    llm_calls=llm_calls,
                    estimated_tokens=estimate_tokens(clean_skill),
                    parallel_duration_ms=round(parallel_ms, 2),
                    routing_decision="blocked_by_guardrail",
                ),
                error=out_guard.details,
            )

    # ── 6. Step 9: Structured Learning Plan Ticket ──────────────────────────
    t_t = time.perf_counter()
    ticket = build_learning_plan_ticket(
        skill=analysis.normalized_skill,
        analysis=analysis,
        route_taken=route_taken,
        weekly_hours=weekly_hours,
        roadmap=roadmap,
        clarification_message=clarification_msg,
    )
    trace.record_span(
        "plan_ticket_builder",
        (time.perf_counter() - t_t) * 1000,
        status="ok",
        metadata={"roadmap_id": ticket.roadmap_id, "priority": ticket.priority_depth},
    )

    # Token usage estimate (prompt + output JSON/text)
    out_text = roadmap.model_dump_json() if roadmap else (clarification_msg or "")
    est_tokens = estimate_tokens(clean_skill) * 5 + estimate_tokens(out_text)

    total_ms = trace.finalize(
        route=route_taken,
        cache_status=cache_status,
        guardrail_status="PASS" if (out_guard is None or out_guard.passed) else "WARN",
        execution_mode=execution_mode,
        estimated_tokens=est_tokens,
        output_summary=roadmap.model_dump() if roadmap else {"clarification": clarification_msg},
    )

    response = PipelineResponse(
        ok=True,
        skill_input=skill_input,
        normalized_skill=analysis.normalized_skill,
        roadmap=roadmap,
        analysis=analysis,
        ticket=ticket,
        input_guardrail=in_guard,
        output_guardrail=out_guard,
        telemetry=PipelineTelemetry(
            trace_id=trace.trace_id,
            execution_mode=execution_mode,  # type: ignore[arg-type]
            model_name=llm_status["model_name"] if execution_mode == "LIVE_GEMINI" else "local-demo-engine",
            cache_status=cache_status,  # type: ignore[arg-type]
            cache_backend=roadmap_cache.backend_name,
            langfuse_status=observability.status_label,
            latency_ms=total_ms,
            llm_calls=llm_calls,
            estimated_tokens=est_tokens,
            parallel_duration_ms=round(parallel_ms, 2),
            routing_decision=route_taken,
        ),
        metadata={"fallback_notice": fallback_notice} if fallback_notice else {},
    )

    # ── 7. Cache Store (only successful valid roadmaps) ─────────────────────
    if use_cache and settings.enable_cache and roadmap is not None and not fallback_notice:
        roadmap_cache.set(cache_key, response.model_dump(mode="json"))

    return response
