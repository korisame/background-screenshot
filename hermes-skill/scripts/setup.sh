#!/bin/bash
# setup.sh — One-time setup for background-screenshot skill.
# Run this once after installing the skill.

set -e

echo "background-screenshot setup"
echo "==========================="

# 1. Install pyobjc-framework-Quartz
echo ""
echo "[1/3] Checking pyobjc-framework-Quartz..."
PYTHON=""
for CANDIDATE in /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11 /opt/homebrew/bin/python3 python3; do
    if command -v "$CANDIDATE" &>/dev/null; then
        if "$CANDIDATE" -c "import Quartz" 2>/dev/null; then
            PYTHON="$CANDIDATE"
            echo "    OK — Quartz found ($PYTHON)"
            break
        else
            echo "    Installing on $CANDIDATE..."
            "$CANDIDATE" -m pip install pyobjc-framework-Quartz --break-system-packages --quiet && \
            PYTHON="$CANDIDATE" && \
            echo "    OK — installed" && break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "    FAILED — could not install Quartz. Install Homebrew Python first:"
    echo "    brew install python@3.13"
    exit 1
fi

# 2. Chrome remote debugging via LaunchAgent
echo ""
echo "[2/3] Configuring Chrome remote debugging (port 9222)..."

PLIST="$HOME/Library/LaunchAgents/com.background-screenshot.chrome-debug.plist"

# Check if Chrome is already running with debug port
if curl -s http://localhost:9222/json >/dev/null 2>&1; then
    echo "    OK — Chrome debug port already active"
else
    # Create a wrapper that relaunches Chrome with the debug flag if not running
    cat > "$PLIST" << 'PLIST_EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.background-screenshot.chrome-debug</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>-c</string>
        <string>open -a "Google Chrome" --args --remote-debugging-port=9222 --remote-allow-origins=http://localhost</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardErrorPath</key>
    <string>/tmp/chrome-debug.log</string>
</dict>
</plist>
PLIST_EOF

    launchctl load "$PLIST" 2>/dev/null || true
    sleep 2

    if curl -s http://localhost:9222/json >/dev/null 2>&1; then
        echo "    OK — Chrome debug port enabled"
    else
        echo "    NOTE — Chrome will use debug port next time it launches."
        echo "    To activate now: quit Chrome and reopen it, or run:"
        echo "    open -a 'Google Chrome' --args --remote-debugging-port=9222"
    fi
fi

# 3. Screen Recording permission
echo ""
echo "[3/3] Screen Recording permission..."
if "$PYTHON" -c "
import Quartz, subprocess
w = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionAll, Quartz.kCGNullWindowID)
print('OK' if w else 'NO')
" 2>/dev/null | grep -q OK; then
    echo "    OK — Screen Recording permission granted"
else
    echo "    REQUIRED — Open System Settings and grant Screen Recording to Terminal."
    echo "    System Settings -> Privacy & Security -> Screen Recording -> enable Terminal"
    open "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture"
fi

echo ""
echo "Setup complete. The skill is ready to use."
