"""Component 3.3: Automated Evaluation Suite Runner (CLI & Gradio-callable).

Usage:
    python -m evaluation.evaluate
    python -m evaluation.evaluate --demo
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import settings
from evaluation.metrics import evaluate_case
from src.workflow import run_learning_path_pipeline


def run_evaluation_suite(*, force_demo: bool = False, save_report: bool = True) -> dict[str, Any]:
    """Execute all synthetic evaluation cases and aggregate accuracy metrics."""
    dataset_path = settings.data_dir / "synthetic_test_cases.json"
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    cases = dataset["cases"]

    results: list[dict[str, Any]] = []
    for case in cases:
        response = run_learning_path_pipeline(
            case["input"],
            current_level="Beginner",
            weekly_hours=6,
            use_cache=False,
            force_demo=force_demo,
        )
        results.append(evaluate_case(case, response))

    total = len(results)
    pass_count = sum(1 for r in results if r["status"] == "PASS")
    guard_acc = round(sum(1 for r in results if r["guardrail_ok"]) / total * 100, 1)
    route_acc = round(sum(1 for r in results if r["route_ok"]) / total * 100, 1)
    schema_acc = round(sum(1 for r in results if r["schema_ok"]) / total * 100, 1)
    stage_acc = round(sum(1 for r in results if r["stage_count_ok"]) / total * 100, 1)
    avg_kw = round(sum(r["keyword_score"] for r in results) / total * 100, 1)
    avg_lat = round(sum(r["latency_ms"] for r in results) / total, 2)

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset": dataset["_metadata"]["dataset_name"],
        "synthetic_data": True,
        "summary": {
            "total_cases": total,
            "passed_cases": pass_count,
            "failed_cases": total - pass_count,
            "overall_pass_rate_pct": round(pass_count / total * 100, 1),
            "guardrail_accuracy_pct": guard_acc,
            "routing_accuracy_pct": route_acc,
            "schema_validity_pct": schema_acc,
            "stage_bound_accuracy_pct": stage_acc,
            "avg_topic_grounding_pct": avg_kw,
            "avg_latency_ms": avg_lat,
        },
        "results": results,
    }

    if save_report:
        _write_reports(report)

    return report


def _write_reports(report: dict[str, Any]) -> None:
    out_dir: Path = settings.eval_reports_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "latest_report.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    s = report["summary"]
    lines = [
        "# PathForge AI — Latest Evaluation Report",
        "",
        f"- **Generated (UTC):** {report['generated_at_utc']}",
        f"- **Dataset:** {report['dataset']} (Synthetic = `{report['synthetic_data']}`)",
        "",
        "## Summary KPIs",
        "",
        "| Metric | Score |",
        "| :--- | ---: |",
        f"| Overall Pass Rate | **{s['overall_pass_rate_pct']}%** ({s['passed_cases']}/{s['total_cases']}) |",
        f"| Guardrail Accuracy | {s['guardrail_accuracy_pct']}% |",
        f"| Routing Accuracy | {s['routing_accuracy_pct']}% |",
        f"| Schema Validity | {s['schema_validity_pct']}% |",
        f"| Stage Bound Accuracy | {s['stage_bound_accuracy_pct']}% |",
        f"| Avg Topic Grounding | {s['avg_topic_grounding_pct']}% |",
        f"| Avg Latency | {s['avg_latency_ms']} ms |",
        "",
        "## Per-Case Results",
        "",
        "| ID | Category | Input | Expected Route | Actual Route | Keyword Score | Latency (ms) | Status |",
        "| :--- | :--- | :--- | :--- | :--- | ---: | ---: | :--- |",
    ]
    for r in report["results"]:
        lines.append(
            f"| {r['id']} | {r['category']} | `{r['input']}` | `{r['expected_route']}` | "
            f"`{r['actual_route']}` | {int(r['keyword_score']*100)}% | {r['latency_ms']} | **{r['status']}** |"
        )
    (out_dir / "latest_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run PathForge AI Evaluation Suite")
    parser.add_argument("--demo", action="store_true", help="Force local demo mode")
    args = parser.parse_args()

    report = run_evaluation_suite(force_demo=args.demo, save_report=True)
    s = report["summary"]
    print("=== PathForge AI Evaluation Summary ===")
    print(f"Pass Rate          : {s['overall_pass_rate_pct']}% ({s['passed_cases']}/{s['total_cases']})")
    print(f"Guardrail Accuracy : {s['guardrail_accuracy_pct']}%")
    print(f"Routing Accuracy   : {s['routing_accuracy_pct']}%")
    print(f"Schema Validity    : {s['schema_validity_pct']}%")
    print(f"Topic Grounding    : {s['avg_topic_grounding_pct']}%")
    print(f"Avg Latency        : {s['avg_latency_ms']} ms")
    print(f"Saved reports to   : {settings.eval_reports_dir}")


if __name__ == "__main__":
    main()
