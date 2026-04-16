"""
Step 0: Validate Environment
=============================
Checks that all prerequisites are in place before running the demo.
Run this first to catch configuration issues early.

Usage:
    python 00_validate_environment.py
"""

import sys
import importlib

print("=" * 60)
print(" Azure AI Foundry Observability Demo - Environment Check")
print("=" * 60)

# ── 1. Python version ────────────────────────────────────────
print(f"\n[1/5] Python version: {sys.version}")
if sys.version_info < (3, 9):
    print("  ✗ Python 3.9+ is required")
    sys.exit(1)
print("  ✓ OK")

# ── 2. Required packages ────────────────────────────────────
print("\n[2/5] Checking required packages...")
required_packages = {
    "azure.ai.projects": "azure-ai-projects",
    "azure.identity": "azure-identity",
    "opentelemetry": "opentelemetry-sdk",
    "azure.core.tracing.opentelemetry": "azure-core-tracing-opentelemetry",
    "azure.monitor.opentelemetry": "azure-monitor-opentelemetry",
    "dotenv": "python-dotenv",
    "rich": "rich",
}
all_ok = True
for module, package in required_packages.items():
    try:
        importlib.import_module(module)
        print(f"  ✓ {package}")
    except ImportError:
        print(f"  ✗ {package} — run: pip install {package}")
        all_ok = False

if not all_ok:
    print("\n  Install all packages: pip install -r requirements.txt")

# ── 3. Environment variables ─────────────────────────────────
print("\n[3/5] Checking environment variables...")
from dotenv import load_dotenv
import os

load_dotenv(override=True)

env_vars = {
    "FOUNDRY_PROJECT_ENDPOINT": ("Required", True),
    "FOUNDRY_MODEL_NAME": ("Required", True),
    "DEMO_AGENT_NAME": ("Optional (default: observability-demo-agent)", False),
    "APPLICATION_INSIGHTS_CONNECTION_STRING": ("Optional (auto-resolved from project)", False),
}

for var, (desc, required) in env_vars.items():
    value = os.environ.get(var, "")
    if value:
        display = value[:40] + "..." if len(value) > 40 else value
        print(f"  ✓ {var} = {display}")
    elif required:
        print(f"  ✗ {var} — {desc} — NOT SET")
        all_ok = False
    else:
        print(f"  - {var} — {desc} — not set (OK)")

# ── 4. Azure CLI login ──────────────────────────────────────
print("\n[4/5] Checking Azure CLI authentication...")
try:
    from azure.identity import DefaultAzureCredential
    credential = DefaultAzureCredential()
    token = credential.get_token("https://management.azure.com/.default")
    print("  ✓ Azure credentials available")
    credential.close()
except Exception as e:
    print(f"  ✗ Azure auth failed: {e}")
    print("  Run: az login")
    all_ok = False

# ── 5. Foundry project connectivity ─────────────────────────
endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
if endpoint:
    print("\n[5/5] Testing Foundry project connectivity...")
    try:
        from azure.ai.projects import AIProjectClient
        from azure.identity import DefaultAzureCredential

        with (
            DefaultAzureCredential() as cred,
            AIProjectClient(endpoint=endpoint, credential=cred) as client,
        ):
            conn_str = client.telemetry.get_application_insights_connection_string()
            if conn_str:
                print("  ✓ Connected to Foundry project")
                print("  ✓ Application Insights is connected")
            else:
                print("  ✓ Connected to Foundry project")
                print("  ⚠ Application Insights NOT connected — connect it in the portal")
                print("    Go to Agents > Traces > Connect in the Foundry portal")
    except Exception as e:
        print(f"  ✗ Could not connect to Foundry project: {e}")
        all_ok = False
else:
    print("\n[5/5] Skipping connectivity check (FOUNDRY_PROJECT_ENDPOINT not set)")

# ── Summary ──────────────────────────────────────────────────
print("\n" + "=" * 60)
if all_ok:
    print(" ✓ All checks passed! You are ready to run the demo.")
else:
    print(" ✗ Some checks failed. Fix the issues above before proceeding.")
print("=" * 60)
