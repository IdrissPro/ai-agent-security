from __future__ import annotations

from src.domain.schemas import EvalMetric, EvalRunResponse


def render_markdown_report(run: EvalRunResponse) -> str:
    lines = [
        f"# Eval Run {run.eval_run_id}",
        f"- Started: {run.started_at.isoformat()}",
        f"- Completed: {run.completed_at.isoformat()}",
        "## Metrics",
    ]
    for metric in run.metrics:
        lines.append(f"- {metric.name}: {metric.value:.4f}")
    lines.append("## Cases")
    for result in run.case_results:
        lines.append(f"- {result.get('case_id')}: {result.get('status', 'unknown')}")
    return "\n".join(lines)


def metric_map(metrics: list[EvalMetric]) -> dict[str, float]:
    return {metric.name: metric.value for metric in metrics}
