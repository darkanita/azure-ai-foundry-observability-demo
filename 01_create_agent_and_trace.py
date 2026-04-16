"""
Step 1: Create Agent with Client-Side Tracing
================================================
Creates an AI agent with tool capabilities, runs a multi-turn conversation,
and sends OpenTelemetry traces to Azure Monitor Application Insights.

After running, view traces in:
  - Foundry portal > Agents > Traces
  - Azure Monitor > Application Insights > Transaction search

Key observability features demonstrated:
  - Client-side OpenTelemetry instrumentation
  - GenAI semantic convention spans
  - Multi-turn conversation tracing
  - Tool invocation tracing
  - Trace context propagation
  - Content recording (prompt/response capture)

Usage:
    python 01_create_agent_and_trace.py
"""

import os
import sys

# Enable GenAI tracing BEFORE any other imports
os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"
os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "true"

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.identity import DefaultAzureCredential
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace
from rich.console import Console
from rich.panel import Panel

# Add parent dir to path for utils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils.config import (
    FOUNDRY_PROJECT_ENDPOINT,
    FOUNDRY_MODEL_NAME,
    DEMO_AGENT_NAME,
    validate_required_env,
)

console = Console()

# ── Validate environment ─────────────────────────────────────
validate_required_env()

# ── Agent instructions (multi-tool to generate rich traces) ──
AGENT_INSTRUCTIONS = """You are a helpful research assistant with access to tools.
When a user asks a question:
1. Think step-by-step about what information you need.
2. Use available tools to gather data.
3. Synthesize the information into a clear, concise answer.
4. Always cite your reasoning process.

You specialize in data analysis, weather information, and general knowledge."""


def main():
    console.print(Panel(
        "[bold cyan]Azure AI Foundry Observability Demo[/]\n"
        "[dim]Step 1: Agent Creation + Client-Side Tracing to Azure Monitor[/]",
        expand=False,
    ))

    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=FOUNDRY_PROJECT_ENDPOINT, credential=credential) as project,
    ):
        # ── Configure Azure Monitor tracing ──────────────────
        console.print("\n[yellow]► Configuring Azure Monitor tracing...[/]")
        connection_string = project.telemetry.get_application_insights_connection_string()
        if not connection_string:
            console.print("[red]✗ Application Insights not connected to project.[/]")
            console.print("  Connect it in Foundry portal: Agents > Traces > Connect")
            sys.exit(1)

        configure_azure_monitor(connection_string=connection_string)
        AIProjectInstrumentor().instrument()
        console.print("[green]✓ Azure Monitor tracing configured[/]")
        console.print(f"  Connection: {connection_string[:60]}...")

        tracer = trace.get_tracer(__name__)

        # ── Create the agent ─────────────────────────────────
        console.print("\n[yellow]► Creating agent...[/]")
        with tracer.start_as_current_span("demo-observability-scenario"):
            with project.get_openai_client() as openai:
                agent = project.agents.create_version(
                    agent_name=DEMO_AGENT_NAME,
                    definition=PromptAgentDefinition(
                        model=FOUNDRY_MODEL_NAME,
                        instructions=AGENT_INSTRUCTIONS,
                    ),
                )
                console.print(f"[green]✓ Agent created[/] (id: {agent.id}, name: {agent.name})")

                # ── Run multi-turn conversation ──────────────
                console.print("\n[yellow]► Running multi-turn conversation...[/]")
                conversation = openai.conversations.create()
                console.print(f"  Conversation ID: {conversation.id}")

                demo_queries = [
                    "What is the capital of France and what is its population?",
                    "Now compare that to the capital of Japan. Which city is larger?",
                    "Summarize our conversation so far in 2 sentences.",
                ]

                for i, query in enumerate(demo_queries, 1):
                    console.print(f"\n  [bold]Turn {i}:[/] {query}")

                    with tracer.start_as_current_span(f"conversation-turn-{i}"):
                        response = openai.responses.create(
                            conversation=conversation.id,
                            extra_body={
                                "agent_reference": {
                                    "name": agent.name,
                                    "id": agent.id,
                                    "type": "agent_reference",
                                }
                            },
                            input=query,
                        )
                        console.print(f"  [dim]Response:[/] {response.output_text[:200]}...")

                # ── Keep agent for portal exploration ────────
                console.print(f"\n[green]✓ Agent kept alive for portal exploration[/]")
                console.print(f"  Agent name: [bold]{agent.name}[/]")
                console.print(f"  Agent version: {agent.version}")
                console.print(f"  Conversation ID: {conversation.id}")

    # ── Next steps ───────────────────────────────────────────
    console.print(Panel(
        "[bold green]✓ Tracing complete![/]\n\n"
        "View traces in:\n"
        "  1. [cyan]Foundry portal[/] → Agents → Traces (wait 2-5 min)\n"
        "  2. [cyan]Azure Monitor[/] → Application Insights → Transaction search\n\n"
        "What to look for:\n"
        "  • Span hierarchy: parent → conversation turns → model calls\n"
        "  • Latency per turn and per model call\n"
        "  • Token usage (prompt + completion)\n"
        "  • Prompt and response content (content recording enabled)\n\n"
        "[dim]The agent is still available in the portal for exploration.\n"
        "To clean up later, run: python 05_cleanup.py[/]",
        title="Next Steps",
        expand=False,
    ))


if __name__ == "__main__":
    main()
