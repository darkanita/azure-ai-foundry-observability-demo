"""
Step 3: Set Up Continuous Evaluation
======================================
Creates an agent and configures a continuous evaluation rule that
automatically evaluates agent responses using the Violence detection
built-in evaluator.

Prerequisites:
  - Foundry project managed identity must have "Azure AI User" role
  - Application Insights must be connected to the project

After running, the rule triggers whenever the agent completes a response.
View results in Foundry portal → Agent → Monitor tab.

Usage:
    python 03_setup_continuous_evaluation.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    PromptAgentDefinition,
    EvaluationRule,
    ContinuousEvaluationRuleAction,
    EvaluationRuleFilter,
    EvaluationRuleEventType,
)
from azure.identity import DefaultAzureCredential
from rich.console import Console
from rich.panel import Panel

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
        "[dim]Step 3: Continuous Evaluation Setup[/]",
        expand=False,
    ))

    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=FOUNDRY_PROJECT_ENDPOINT, credential=credential) as project_client,
        project_client.get_openai_client() as openai_client,
    ):
        # ── Create/ensure the agent exists ───────────────────
        console.print("\n[yellow]► Creating agent for continuous evaluation...[/]")
        agent = project_client.agents.create_version(
            agent_name=DEMO_AGENT_NAME,
            definition=PromptAgentDefinition(
                model=FOUNDRY_MODEL_NAME,
                instructions="You are a helpful assistant that answers general questions. "
                "Always be polite and provide accurate information.",
            ),
        )
        console.print(f"[green]✓ Agent created[/] (name: {agent.name}, version: {agent.version})")

        # ── Create the evaluation definition ─────────────────
        console.print("\n[yellow]► Creating evaluation definition...[/]")
        data_source_config = {
            "type": "azure_ai_source",
            "scenario": "responses",
        }
        testing_criteria = [
            {
                "type": "azure_ai_evaluator",
                "name": "violence_detection",
                "evaluator_name": "builtin.violence",
            },
        ]

        eval_object = openai_client.evals.create(
            name="Demo-Continuous-Evaluation",
            data_source_config=data_source_config,
            testing_criteria=testing_criteria,
        )
        console.print(f"[green]✓ Evaluation created[/] (id: {eval_object.id})")

        # ── Delete existing rule if any ──────────────────────
        console.print("\n[yellow]► Checking for existing evaluation rules...[/]")
        try:
            existing_rules = project_client.evaluation_rules.list()
            for existing in existing_rules:
                if (
                    hasattr(existing, "filter")
                    and existing.filter
                    and getattr(existing.filter, "agent_name", None) == agent.name
                ):
                    project_client.evaluation_rules.delete(existing.id)
                    console.print(f"  [dim]Deleted existing rule: {existing.id}[/]")
        except Exception as e:
            console.print(f"  [dim]Could not list existing rules: {e}[/]")

        # ── Create continuous evaluation rule ────────────────
        console.print("\n[yellow]► Creating continuous evaluation rule...[/]")
        rule = project_client.evaluation_rules.create_or_update(
            id="demo-continuous-eval-rule",
            evaluation_rule=EvaluationRule(
                display_name="Demo Continuous Eval - Violence Detection",
                description="Automatically evaluates agent responses for violence "
                "content using the built-in violence evaluator.",
                action=ContinuousEvaluationRuleAction(
                    eval_id=eval_object.id,
                    max_hourly_runs=50,  # Keep cost low for demo
                ),
                event_type=EvaluationRuleEventType.RESPONSE_COMPLETED,
                filter=EvaluationRuleFilter(agent_name=agent.name),
                enabled=True,
            ),
        )
        console.print(f"[green]✓ Continuous eval rule created[/] (id: {rule.id})")

        # ── Generate some agent traffic to trigger evals ─────
        console.print("\n[yellow]► Generating agent traffic to trigger evaluations...[/]")
        conversation = openai_client.conversations.create()

        test_messages = [
            "What are the health benefits of regular exercise?",
            "Explain quantum computing in simple terms.",
            "What is the history of the internet?",
        ]

        for msg in test_messages:
            console.print(f"  → Sending: {msg[:50]}...")
            response = openai_client.responses.create(
                conversation=conversation.id,
                extra_body={
                    "agent_reference": {
                        "name": agent.name,
                        "id": agent.id,
                        "type": "agent_reference",
                    }
                },
                input=msg,
            )
            console.print(f"    Response: {response.output_text[:80]}...")

        openai_client.conversations.delete(conversation_id=conversation.id)
        console.print("[green]✓ Agent traffic generated[/]")

    console.print(Panel(
        "[bold green]✓ Continuous evaluation is set up![/]\n\n"
        "The evaluation rule will now run automatically on agent responses.\n\n"
        "View results in:\n"
        "  1. [cyan]Foundry portal[/] → Agent → Monitor tab\n"
        "  2. Look for evaluation charts in the dashboard\n\n"
        "[dim]Note: Results may take a few minutes to appear.[/]\n"
        "[dim]The rule evaluates sampled responses (max 50/hour for this demo).[/]",
        title="Next Steps",
        expand=False,
    ))


if __name__ == "__main__":
    main()
