"""
Shared tracing setup helpers for the Azure AI Foundry Observability Demo.
Provides functions to configure OpenTelemetry tracing to Azure Monitor or console.
"""

import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter


def setup_azure_monitor_tracing(connection_string: str) -> trace.Tracer:
    """Configure tracing to Azure Monitor Application Insights."""
    from azure.monitor.opentelemetry import configure_azure_monitor

    configure_azure_monitor(connection_string=connection_string)
    return trace.get_tracer(__name__)


def setup_console_tracing() -> trace.Tracer:
    """Configure tracing to console output (local debugging)."""
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(__name__)


def enable_genai_tracing():
    """Enable experimental GenAI tracing instrumentation."""
    os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"

    from azure.ai.projects.telemetry import AIProjectInstrumentor
    AIProjectInstrumentor().instrument()


def enable_content_recording():
    """Enable recording of message contents in traces (development only)."""
    os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "true"
