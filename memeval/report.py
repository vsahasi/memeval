"""Generate markdown evaluation report."""

from datetime import datetime


SCORE_EMOJI = {
    "exact_recall": "pass",
    "partial_recall": "partial",
    "wrong": "FAIL",
    "hallucinated": "FAIL*",
    "error": "ERR",
}


def generate_report(results: list[dict], output_path: str) -> str:
    """Generate markdown report from eval results.
    results: list of {scenario, backend, query, response, ground_truth, score, reasoning}
    """
    if not results:
        report = "# MemEval Report\n\nNo results to report.\n"
        with open(output_path, "w") as f:
            f.write(report)
        return report

    scenarios = {}
    for r in results:
        scenarios.setdefault(r["scenario"], []).append(r)

    backends = sorted(set(r["backend"] for r in results))

    lines = [
        "# MemEval Report",
        f"\n*Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n",
        "## Summary\n",
        "| Scenario | " + " | ".join(backends) + " |",
        "|" + "---|" * (len(backends) + 1),
    ]

    for scenario_name, scenario_results in scenarios.items():
        row = f"| {scenario_name} "
        for backend in backends:
            match = next((r for r in scenario_results if r["backend"] == backend), None)
            if match:
                row += f"| {SCORE_EMOJI.get(match['score'], match['score'])} "
            else:
                row += "| - "
        row += "|"
        lines.append(row)

    lines.append("\n### Win Count\n")
    for backend in backends:
        wins = sum(1 for r in results if r["backend"] == backend and r["score"] == "exact_recall")
        lines.append(f"- **{backend}**: {wins}/{len(scenarios)} exact recalls")

    lines.append("\n## Detailed Results\n")
    for scenario_name, scenario_results in scenarios.items():
        lines.append(f"### {scenario_name}\n")
        lines.append(f"**Query:** {scenario_results[0]['query']}\n")
        lines.append(f"**Ground Truth:** {scenario_results[0]['ground_truth']}\n")
        for r in scenario_results:
            lines.append(f"#### {r['backend']}\n")
            lines.append(f"**Score:** {r['score']}\n")
            lines.append(f"**Response:** {r['response']}\n")
            lines.append(f"**Reasoning:** {r['reasoning']}\n")

    failures = [r for r in results if r["score"] in ("wrong", "hallucinated")]
    if failures:
        lines.append("## Failure Analysis\n")
        for f in failures:
            lines.append(f"- **{f['backend']}** on `{f['scenario']}`: {f['reasoning']}")
        lines.append("")

    lines.append("## What an Eval Product Inside Mem0 Could Look Like\n")
    lines.append("1. **Regression test suite**: Run these scenarios on every Mem0 release. If a score drops, block the deploy.\n")
    lines.append("2. **Custom scenario builder**: Let enterprise customers define their own scenarios with domain-specific facts and queries.\n")
    lines.append("3. **Memory debugger**: Show which memories were retrieved for a query, why they were ranked that way, and which were missed.\n")
    lines.append("4. **A/B testing**: Compare memory configs (different embedding models, chunking strategies, decay functions) on the same scenario suite.\n")
    lines.append("5. **Dashboard**: Track memory accuracy over time across deployments — the metric enterprise buyers will ask for.\n")

    report = "\n".join(lines)
    with open(output_path, "w") as f:
        f.write(report)
    return report
