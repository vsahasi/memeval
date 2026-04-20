#!/usr/bin/env python3
"""MemEval: evaluate memory systems on standardized scenarios."""

import os
import uuid
import click
from dotenv import load_dotenv

load_dotenv()

from memeval.scenarios import SCENARIOS
from memeval.backends import Mem0Backend, NaiveRAGBackend, LongContextBackend
from memeval.judge import judge
from memeval.report import generate_report


@click.command()
@click.option("--output", "-o", default="reports/report.md", help="Output report path")
@click.option("--backend", "-b", multiple=True, default=["mem0", "rag", "longctx"],
              help="Backends to test (mem0, rag, longctx)")
@click.option("--scenario", "-s", multiple=True, default=None,
              help="Specific scenarios to run (default: all)")
def main(output, backend, scenario):
    """Run memory evaluation scenarios and generate a report."""
    backend_map = {
        "mem0": Mem0Backend,
        "rag": NaiveRAGBackend,
        "longctx": LongContextBackend,
    }

    backends = [backend_map[b]() for b in backend if b in backend_map]
    scenarios = SCENARIOS if not scenario else [s for s in SCENARIOS if s["name"] in scenario]

    click.echo(f"Running {len(scenarios)} scenarios x {len(backends)} backends\n")

    results = []
    for s in scenarios:
        click.echo(f"  Scenario: {s['name']} ({s['category']})")
        for b in backends:
            user_id = f"eval_{uuid.uuid4().hex[:8]}"
            try:
                if s.get("_cross_session"):
                    # New instance tests persistence: Mem0 persists externally,
                    # in-memory backends (RAG, LongContext) will fail — that's the point
                    b.add_turns(s["turns"], user_id)
                    b2 = type(b)()
                    response = b2.query(s["query"], user_id)
                else:
                    b.add_turns(s["turns"], user_id)
                    response = b.query(s["query"], user_id)

                grade = judge(s["query"], response, s["ground_truth"])
                click.echo(f"    {b.name}: {grade['score']}")

                results.append({
                    "scenario": s["name"],
                    "backend": b.name,
                    "query": s["query"],
                    "response": response,
                    "ground_truth": s["ground_truth"],
                    "score": grade["score"],
                    "reasoning": grade["reasoning"],
                })
            except Exception as e:
                click.echo(f"    {b.name}: ERROR - {e}")
                results.append({
                    "scenario": s["name"],
                    "backend": b.name,
                    "query": s["query"],
                    "response": f"ERROR: {e}",
                    "ground_truth": s["ground_truth"],
                    "score": "error",
                    "reasoning": str(e),
                })
            finally:
                b.reset(user_id)

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    report = generate_report(results, output)
    click.echo(f"\nReport saved to {output}")
    click.echo("\n" + "=" * 60)
    click.echo(report)


if __name__ == "__main__":
    main()
