#!/bin/bash
# capture.sh — Universal background screenshot entry point.
#
# Usage:
#   bash capture.sh "App Name" /tmp/out.png [window_index] [--title "keyword"]
#   bash capture.sh chrome /tmp/out.png [--title "keyword"] [--url "keyword"] [tab_index]
#   bash capture.sh --list
#   bash capture.sh chrome --list
#
# For Chrome, uses CDP (DevTools Protocol) to capture actual page content.
# For all other apps, uses the macOS Quartz API.
# Falls back automatically if CDP is not available.

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/window_screenshot.py"
CHROME_SCRIPT="$SCRIPT_DIR/capture_chrome.py"

# ---------------------------------------------------------------------------
# Find a Python with Quartz available, install if needed
# ---------------------------------------------------------------------------
find_python() {
    for PYTHON in \
        /opt/homebrew/bin/python3.13 \
        /opt/homebrew/bin/python3.12 \
        /opt/homebrew/bin/python3.11 \
        /opt/homebrew/bin/python3 \
        /usr/local/bin/python3 \
        python3 python; do
        command -v "$PYTHON" &>/dev/null || continue
        "$PYTHON" -c "import Quartz" 2>/dev/null && echo "$PYTHON" && return 0
    done
    return 1
}

ensure_python() {
    PYTHON=$(find_python) && echo "$PYTHON" && return 0
    echo "Installing pyobjc-framework-Quartz..." >&2
    for CANDIDATE in /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3 python3; do
        command -v "$CANDIDATE" &>/dev/null || continue
        "$CANDIDATE" -m pip install pyobjc-framework-Quartz \
            --break-system-packages --quiet 2>/dev/null && \
        echo "$CANDIDATE" && return 0
    done
    echo "Error: could not find or install pyobjc-framework-Quartz." >&2
    echo "Run: bash $SCRIPT_DIR/setup.sh" >&2
    exit 1
}

# ---------------------------------------------------------------------------
# --list (global or per-app)
# ---------------------------------------------------------------------------
if [ "$1" = "--list" ]; then
    PYTHON=$(ensure_python)
    echo "=== Chrome tabs (CDP) ==="
    "$PYTHON" "$CHROME_SCRIPT" --list 2>/dev/null || echo "  CDP not available"
    echo ""
    echo "=== All app windows (Quartz) ==="
    "$PYTHON" "$PYTHON_SCRIPT" --list
    exit 0
fi

APP="${1:-}"
if [ -z "$APP" ]; then
    echo "Usage: bash capture.sh 'App Name' output.png [options]"
    echo "       bash capture.sh --list"
    exit 1
fi

# ---------------------------------------------------------------------------
# Chrome: try CDP first, fall back to Quartz
# ---------------------------------------------------------------------------
APP_LOWER=$(echo "$APP" | tr '[:upper:]' '[:lower:]')

if [[ "$APP_LOWER" == *"chrome"* ]]; then
    PYTHON=$(ensure_python)

    # Separate chrome-specific args from generic ones
    OUTPUT="${2:-/tmp/bg_chrome.png}"
    shift 2 2>/dev/null || shift $# 2>/dev/null

    # Try CDP
    if "$PYTHON" "$CHROME_SCRIPT" "$OUTPUT" "$@" 2>/dev/null; then
        exit 0
    fi

    echo "CDP unavailable — falling back to Quartz (toolbar only)." >&2
    echo "Run: bash $SCRIPT_DIR/setup.sh  to enable full Chrome tab capture." >&2
    "$PYTHON" "$PYTHON_SCRIPT" "Google Chrome" "$OUTPUT" "$@"
    exit $?
fi

# ---------------------------------------------------------------------------
# All other apps: Quartz
# ---------------------------------------------------------------------------
PYTHON=$(ensure_python)
exec "$PYTHON" "$PYTHON_SCRIPT" "$@"
