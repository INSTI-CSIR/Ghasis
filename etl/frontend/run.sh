#!/bin/bash
# ISO 28258 ETL Frontend Launcher for Mac/Linux
# Run this script to start the ETL interface

echo "========================================"
echo "  ISO 28258 ETL - Data Import Tool"
echo "========================================"
echo

# Navigate to the etl directory (parent of frontend)
cd "$(dirname "$0")/.."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "Installing uv package manager..."
    pip install uv
    if [ $? -ne 0 ]; then
        echo
        echo "ERROR: Failed to install uv. Please ensure Python and pip are installed."
        echo
        exit 1
    fi
fi

echo "Installing dependencies..."
uv sync
if [ $? -ne 0 ]; then
    echo
    echo "ERROR: Failed to install dependencies."
    echo
    exit 1
fi

# Skip Streamlit onboarding email prompt
STREAMLIT_CONFIG_DIR="$HOME/.streamlit"
STREAMLIT_CREDENTIALS="$STREAMLIT_CONFIG_DIR/credentials.toml"
if [ ! -f "$STREAMLIT_CREDENTIALS" ]; then
    mkdir -p "$STREAMLIT_CONFIG_DIR"
    echo '[general]' > "$STREAMLIT_CREDENTIALS"
    echo 'email = ""' >> "$STREAMLIT_CREDENTIALS"
fi

echo
echo "Starting ISO 28258 ETL interface..."
echo "The application will open in your web browser."
echo
echo "========================================"
echo "  KEEP THIS WINDOW OPEN"
echo "========================================"
echo "The ETL tool runs in this window."
echo "To stop: use the Stop button in the app"
echo "         or press Ctrl+C here"
echo "========================================"
echo

uv run streamlit run frontend/app.py --browser.gatherUsageStats false --client.toolbarMode minimal
