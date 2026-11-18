#!/usr/bin/env python3
"""Entry point for running the ISO 28258 ETL UI via uv run etl-ui."""

import os
import sys


def main():
    """Launch the Streamlit app."""
    import subprocess

    # Create a minimal config to skip onboarding prompts
    config_dir = os.path.expanduser("~/.streamlit")
    config_file = os.path.join(config_dir, "credentials.toml")

    if not os.path.exists(config_file):
        os.makedirs(config_dir, exist_ok=True)
        with open(config_file, "w") as f:
            f.write('[general]\nemail = ""\n')

    host = os.environ.get("ETL_UI_HOST", "0.0.0.0")
    port = os.environ.get("ETL_UI_PORT", "8502")
    headless = os.environ.get("ETL_UI_HEADLESS", "true")

    # Prefer the streamlit executable bundled with the same environment
    streamlit = os.path.join(os.path.dirname(sys.executable), "streamlit")
    if not os.path.exists(streamlit):
        streamlit = "streamlit"

    app_path = os.path.join(os.path.dirname(__file__), "app.py")
    sys.exit(subprocess.call([
        streamlit, "run", app_path,
        "--server.address", host,
        "--server.port", port,
        "--server.headless", headless,
        "--browser.gatherUsageStats", "false",
        "--client.toolbarMode", "minimal"
    ]))


if __name__ == "__main__":
    main()
