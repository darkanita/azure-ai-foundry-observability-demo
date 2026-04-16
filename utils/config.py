"""
Shared configuration for the Azure AI Foundry Observability Demo.
Loads environment variables and provides consistent settings across all scripts.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv(override=True)

# Required settings
FOUNDRY_PROJECT_ENDPOINT = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
FOUNDRY_MODEL_NAME = os.environ.get("FOUNDRY_MODEL_NAME", "gpt-4o")
DEMO_AGENT_NAME = os.environ.get("DEMO_AGENT_NAME", "observability-demo-agent")

# Optional
APP_INSIGHTS_CONNECTION_STRING = os.environ.get("APPLICATION_INSIGHTS_CONNECTION_STRING")


def validate_required_env():
    """Validate that all required environment variables are set."""
    missing = []
    if not FOUNDRY_PROJECT_ENDPOINT:
        missing.append("FOUNDRY_PROJECT_ENDPOINT")
    if not FOUNDRY_MODEL_NAME:
        missing.append("FOUNDRY_MODEL_NAME")

    if missing:
        print(f"[ERROR] Missing required environment variables: {', '.join(missing)}")
        print("Copy .env.template to .env and fill in your values.")
        sys.exit(1)
