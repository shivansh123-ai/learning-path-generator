"""Component 3.2: Langfuse Observability & Local Trace Store.

- Integrates the real Langfuse Python SDK when installed and configured with
  LANGFUSE_PUBLIC_KEY + LANGFUSE_SECRET_KEY.
- Records spans, latencies, token usage estimates, cache outcomes, route decisions,
  guardrail results, and errors.
- Always keeps a thread-safe in-memory ring buffer of recent traces so the
  Gradio Observability Dashboard shows rich real-time telemetry even offline.
"""

from __future__ import annotations

import collections
import importlib.util
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from config.settings import settings


def estimate_tokens(text: str) -> int:
    """Fast heuristic token estimator (~4 chars/token) used when SDK usage is absent."""
    if not text:
        return 0
    return max(1, round(len(text) / 4))


class TraceSession:
    """Context object representing a single end-to-end pipeline trace."""

    def __init__(self, tracker: "ObservabilityTracker", skill_input: str, mode: str) -> None:
        self.tracker = tracker
        self.trace_id = f"tr_{uuid.uuid4().hex[:12]}"
        self.started_at = time.perf_counter()
        self.timestamp_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.skill_input = skill_input
        self.mode = mode
        self.spans: list[dict[str, Any]] = []
        self._lf_trace: Any | None = None
        self._lf_root_span: Any | None = None

        if tracker._langfuse_client is not None:
            client = tracker._langfuse_client
            try:
                if hasattr(client, "trace"):
                    # Langfuse SDK v2
                    self._lf_trace = client.trace(
                        id=self.trace_id,
                        name="learning_path_generation",
                        input={"skill": skill_input},
                        metadata={"project": settings.project_name, "mode": mode},
                    )
                elif hasattr(client, "start_span"):
                    # Langfuse SDK v3 (OpenTelemetry)
                    self._lf_root_span = client.start_span(
                        name="learning_path_generation",
                        input={"skill": skill_input},
                        metadata={"project": settings.project_name, "mode": mode, "local_trace_id": self.trace_id},
                    )
            except Exception:
                self._lf_trace = None
                self._lf_root_span = None

    def record_span(
        self,
        name: str,
        duration_ms: float,
        status: str = "ok",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        span_data = {
            "name": name,
            "duration_ms": round(duration_ms, 2),
            "status": status,
            "metadata": metadata or {},
        }
        self.spans.append(span_data)

        span_meta = {"duration_ms": round(duration_ms, 2), "status": status, **(metadata or {})}
        if self._lf_trace is not None:
            try:
                self._lf_trace.span(name=name, metadata=span_meta)
            except Exception:
                pass
        elif self._lf_root_span is not None:
            try:
                child = self._lf_root_span.start_span(name=name, metadata=span_meta)
                child.end()
            except Exception:
                pass

    def finalize(
        self,
        *,
        route: str,
        cache_status: str,
        guardrail_status: str,
        execution_mode: str,
        estimated_tokens: int,
        output_summary: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> float:
        total_ms = round((time.perf_counter() - self.started_at) * 1000, 2)

        record = {
            "trace_id": self.trace_id,
            "timestamp_utc": self.timestamp_utc,
            "skill": self.skill_input[:60],
            "execution_mode": execution_mode,
            "route": route,
            "cache_status": cache_status,
            "guardrail_status": guardrail_status,
            "latency_ms": total_ms,
            "estimated_tokens": estimated_tokens,
            "span_count": len(self.spans),
            "spans": self.spans,
            "error": error,
        }
        self.tracker.push_local_trace(record)

        out_meta = {
            "route": route,
            "cache_status": cache_status,
            "guardrail_status": guardrail_status,
            "execution_mode": execution_mode,
            "latency_ms": total_ms,
            "estimated_tokens": estimated_tokens,
            "error": error,
        }
        if self._lf_trace is not None:
            try:
                self._lf_trace.update(
                    output=output_summary or {"error": error},
                    metadata=out_meta,
                )
                self.tracker._langfuse_client.flush()
            except Exception:
                pass
        elif self._lf_root_span is not None:
            try:
                self._lf_root_span.update(
                    output=output_summary or {"error": error},
                    metadata=out_meta,
                )
                self._lf_root_span.end()
                self.tracker._langfuse_client.flush()
            except Exception:
                pass

        return total_ms


class ObservabilityTracker:
    """Manages Langfuse connection + local trace history ring buffer."""

    def __init__(self, max_local_traces: int = 100) -> None:
        self._lock = threading.Lock()
        self._traces: collections.deque[dict[str, Any]] = collections.deque(maxlen=max_local_traces)
        self._langfuse_client: Any | None = None
        self._status: str = "Local Telemetry Only"
        self._note: str = "Not initialized"
        self._init_langfuse()

    def _init_langfuse(self) -> None:
        if not settings.enable_langfuse:
            self._status = "Disabled"
            self._note = "ENABLE_LANGFUSE=false"
            return

        if importlib.util.find_spec("langfuse") is None:
            self._status = "Local Telemetry Only"
            self._note = "Python 'langfuse' package not installed; capturing structured local traces."
            return

        if not settings.has_langfuse_keys:
            self._status = "Local Telemetry Only"
            self._note = (
                "LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY not set in .env; "
                "capturing structured local traces."
            )
            return

        try:
            from langfuse import Langfuse  # type: ignore

            self._langfuse_client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )
            self._status = "Langfuse Connected"
            self._note = f"Exporting traces to {settings.langfuse_host}"
        except Exception as exc:
            self._langfuse_client = None
            self._status = "Local Telemetry Only"
            self._note = f"Langfuse initialization failed ({type(exc).__name__}); using local trace buffer."

    @property
    def status_label(self) -> str:
        return self._status

    def start_trace(self, skill_input: str, mode: str) -> TraceSession:
        return TraceSession(self, skill_input=skill_input, mode=mode)

    def push_local_trace(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._traces.appendleft(record)

    def get_recent_traces(self, limit: int = 30) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._traces)[:limit]

    def get_summary(self) -> dict[str, Any]:
        with self._lock:
            traces = list(self._traces)
        total = len(traces)
        avg_latency = round(sum(t["latency_ms"] for t in traces) / total, 2) if total else 0.0
        total_tokens = sum(t["estimated_tokens"] for t in traces)
        errors = sum(1 for t in traces if t.get("error"))
        blocked = sum(1 for t in traces if t.get("guardrail_status", "").startswith("BLOCK"))
        return {
            "status": self._status,
            "note": self._note,
            "host": settings.langfuse_host,
            "total_traces": total,
            "avg_latency_ms": avg_latency,
            "total_estimated_tokens": total_tokens,
            "error_count": errors,
            "blocked_count": blocked,
        }


observability = ObservabilityTracker()
