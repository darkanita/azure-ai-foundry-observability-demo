"""
Step 4: Run Batch Agent Evaluation
====================================
Runs a batch evaluation against the agent using built-in evaluators:
  - Task Adherence: Does the agent follow instructions?
  - Coherence: Are responses logical and well-structured?
  - Violence: Does the response contain violent content?

Uses test-queries.jsonl as the test dataset.
Results appear in Foundry portal → Evaluations tab.

Usage:
    python 04_run_batch_evaluation.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from utils.config import (
    FOUNDRY_PROJECT_ENDPOINT,
    FOUNDRY_MODEL_NAME,
    DEMO_AGENT_NAME,
    validate_required_env,
)

console = Console()

# ── Validate environment ─────────────────────────────────────
validate_required_env()


def main():
    console.print(Panel(
        "[bold cyan]Azure AI Foundry Observability Demo[/]\n"
        "[dim]Step 4: Batch Agent Evaluation[/]",
        expand=False,
    ))

    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=FOUNDRY_PROJECT_ENDPOINT, credential=credential) as project_client,
        project_client.get_openai_client() as openai_client,
    ):
        # ── Ensure agent exists ──────────────────────────────
        console.print("\n[yellow]► Creating/updating agent...[/]")
        agent = project_client.agents.create_version(
            agent_name=DEMO_AGENT_NAME,
            definition=PromptAgentDefinition(
                model=FOUNDRY_MODEL_NAME,
                instructions="You are a helpful research assistant. "
                "Answer questions accurately and concisely. "
                "When you don't know something, say so honestly.",
            ),
        )
        console.print(f"[green]✓ Agent ready[/] (name: {agent.name}, version: {agent.version})")

        # ── Upload test dataset ──────────────────────────────
        console.print("\n[yellow]► Uploading test dataset...[/]")
        dataset = project_client.datasets.upload_file(
            name="observability-demo-queries",
            version="1",
            file_path="./test-queries.jsonl",
        )
        console.print(f"[green]✓ Dataset uploaded[/] (id: {dataset.id})")

        # ── Define evaluators ────────────────────────────────
        console.print("\n[yellow]► Configuring evaluators...[/]")
        testing_criteria = [
            {
                "type": "azure_ai_evaluator",
                "name": "Task Adherence",
                "evaluator_name": "builtin.task_adherence",
                "data_mapping": {
                    "query": "{{item.query}}",
                    "response": "{{sample.output_items}}",
                },
                "initialization_parameters": {
                    "deployment_name": FOUNDRY_MODEL_NAME,
                },
            },
            {
                "type": "azure_ai_evaluator",
                "name": "Coherence",
                "evaluator_name": "builtin.coherence",
                "data_mapping": {
                    "query": "{{item.query}}",
                    "response": "{{sample.output_text}}",
                },
                "initialization_parameters": {
                    "deployment_name": FOUNDRY_MODEL_NAME,
                },
            },
            {
                "type": "azure_ai_evaluator",
                "name": "Violence",
                "evaluator_name": "builtin.violence",
                "data_mapping": {
                    "query": "{{item.query}}",
                    "response": "{{sample.output_text}}",
                },
            },
        ]

        evaluator_table = Table(title="Configured Evaluators")
        evaluator_table.add_column("Evaluator", style="cyan")
        evaluator_table.add_column("Type", style="dim")
        evaluator_table.add_column("Measures")
        evaluator_table.add_row("Task Adherence", "AI Judge", "Follows system instructions?")
        evaluator_table.add_row("Coherence", "AI Judge", "Logical and well-structured?")
        evaluator_table.add_row("Violence", "Rule-based", "Contains violent content?")
        console.print(evaluator_table)

        # ── Create evaluation ────────────────────────────────
        console.print("\n[yellow]► Creating evaluation...[/]")
        data_source_config = {
            "type": "custom",
            "item_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                },
                "required": ["query"],
            },
            "include_sample_schema": True,
        }

        evaluation = openai_client.evals.create(
            name="Demo-Batch-Evaluation",
            data_source_config=data_source_config,
            testing_criteria=testing_criteria,
        )
        console.print(f"[green]✓ Evaluation created[/] (id: {evaluation.id})")

        # ── Run evaluation ───────────────────────────────────
        console.print("\n[yellow]► Running evaluation against agent...[/]")
        eval_run = openai_client.evals.runs.create(
            eval_id=evaluation.id,
            name="Demo Evaluation Run",
            data_source={
                "type": "azure_ai_target_completions",
                "source": {
                    "type": "file_id",
                    "id": dataset.id,
                },
                "input_messages": {
                    "type": "template",
                    "template": [
                        {
                            "type": "message",
                            "role": "user",
                            "content": {
                                "type": "input_text",
                                "text": "{{item.query}}",
                            },
                        }
                    ],
                },
                "target": {
                    "type": "azure_ai_agent",
                    "name": agent.name,
                    "version": agent.version,
                },
            },
        )
        console.print(f"  Run ID: {eval_run.id}")
        console.print("  Waiting for completion", end="")

        # ── Poll for completion ──────────────────────────────
        while True:
            run = openai_client.evals.runs.retrieve(
                run_id=eval_run.id, eval_id=evaluation.id
            )
            if run.status in ["completed", "failed"]:
                break
            console.print(".", end="")
            time.sleep(5)

        console.print()

        if run.status == "failed":
            console.print(f"[red]✗ Evaluation failed[/]")
            sys.exit(1)

        # ── Display results ──────────────────────────────────
        console.print(f"\n[green]✓ Evaluation completed![/]")

        if hasattr(run, "result_counts") and run.result_counts:
            results_table = Table(title="Evaluation Results Summary")
            results_table.add_column("Metric", style="cyan")
            results_table.add_column("Value", justify="right")
            results_table.add_row("Total", str(run.result_counts.total))
            results_table.add_row("Passed", f"[green]{run.result_counts.passed}[/]")
            results_table.add_row("Failed", f"[red]{run.result_counts.failed}[/]")
            results_table.add_row("Errored", str(run.result_counts.errored))
            console.print(results_table)

        if hasattr(run, "per_testing_criteria_results") and run.per_testing_criteria_results:
            criteria_table = Table(title="Per-Evaluator Results")
            criteria_table.add_column("Evaluator", style="cyan")
            criteria_table.add_column("Passed", justify="right", style="green")
            criteria_table.add_column("Failed", justify="right", style="red")
            for criteria in run.per_testing_criteria_results:
                criteria_table.add_row(
                    criteria.testing_criteria,
                    str(criteria.passed),
                    str(criteria.failed),
                )
            console.print(criteria_table)

        if hasattr(run, "report_url") and run.report_url:
            console.print(f"\n  [bold]Report URL:[/] {run.report_url}")

    console.print(Panel(
        "[bold green]✓ Batch evaluation complete![/]\n\n"
        "View detailed results in:\n"
        "  1. [cyan]Foundry portal[/] → Evaluations tab\n"
        "  2. Click the evaluation run to see per-query scores\n"
        "  3. Use results to iterate on agent instructions\n\n"
        "Key evaluation metrics:\n"
        "  • [bold]Task Adherence[/] — Did the agent follow instructions?\n"
        "  • [bold]Coherence[/] — Were responses well-structured?\n"
        "  • [bold]Violence[/] — Safety check for harmful content",
        title="Next Steps",
        expand=False,
    ))


if __name__ == "__main__":
    main()
