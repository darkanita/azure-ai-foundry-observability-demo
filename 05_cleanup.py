"""
Step 5: Cleanup
================
Deletes demo agents and resources created during the demo.
Run this after you're done exploring in the Foundry portal.

Usage:
    python 05_cleanup.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from rich.console import Console
from rich.panel import Panel

from utils.config import (
    FOUNDRY_PROJECT_ENDPOINT,
    DEMO_AGENT_NAME,
    validate_required_env,
)

console = Console()
validate_required_env()


def main():
    console.print(Panel(
        "[bold cyan]Azure AI Foundry Observability Demo[/]\n"
        "[dim]Step 5: Cleanup[/]",
        expand=False,
    ))

    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=FOUNDRY_PROJECT_ENDPOINT, credential=credential) as project,
    ):
        # Delete agent versions
        console.print(f"\n[yellow]► Deleting agent '{DEMO_AGENT_NAME}'...[/]")
        try:
            versions = project.agents.list_versions(agent_name=DEMO_AGENT_NAME)
            count = 0
            for version in versions:
                project.agents.delete_version(
                    agent_name=DEMO_AGENT_NAME,
                    agent_version=version.version,
                )
                count += 1
            console.print(f"[green]✓ Deleted {count} agent version(s)[/]")
        except Exception as e:
            console.print(f"[dim]  Agent not found or already deleted: {e}[/]")

        # Delete evaluation rule
        console.print("\n[yellow]► Deleting continuous evaluation rule...[/]")
        try:
            project.evaluation_rules.delete("demo-continuous-eval-rule")
            console.print("[green]✓ Evaluation rule deleted[/]")
        except Exception as e:
            console.print(f"[dim]  Rule not found or already deleted: {e}[/]")

    console.print(Panel(
        "[bold green]✓ Cleanup complete![/]\n"
        "[dim]Agent and evaluation resources have been removed.[/]",
        expand=False,
    ))


if __name__ == "__main__":
    main()
