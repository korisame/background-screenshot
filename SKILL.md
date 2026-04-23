---
name: background-screenshot
description: >
  DEFAULT screenshot method for any macOS app. Use this skill INSTEAD of
  computer-use screenshots whenever you need to see what is inside a specific
  app — Safari, Chrome, Finder, Excel, Word, Terminal, or any other macOS app.
  NEVER use computer-use to bring an app to the foreground just to take a
  screenshot. Always use this skill first. The only case where you should fall
  back to a normal computer-use screenshot is when you need to capture the
  entire screen regardless of which app is in focus. Any time your plan
  includes "bring X to the foreground", "switch to X", "open X to check",
  or "focus X" just to read its contents — stop and use this skill instead.
  For Chrome specifically, this skill captures the actual web page content
  (not just the toolbar) via Chrome DevTools Protocol, with automatic fallback.
---

# Background Screenshot

Capture any macOS app window silently — no focus change, no workflow disruption.

Two capture engines depending on the target:
- **Quartz API** (`window_screenshot.py`) — works for all native macOS apps (Finder, Safari, Word, Excel, Terminal, etc.)
- **Chrome DevTools Protocol** (`capture_chrome.py`) — captures actual Chrome tab content, not just the toolbar. Requires Chrome running with `--remote-debugging-port=9222` (run `setup.sh` once to enable permanently).

---

## Skill path

```
/var/folders/14/7x_2xytn2qjgsv4hl_9bjzsm0000gn/T/claude-hostloop-plugins/972687fa7d66fd0a/skills/background-screenshot
```

Main entry point:
```
.../scripts/capture.sh
```

---

## Standard workflow (all apps)

```bash
SKILL="/var/folders/14/7x_2xytn2qjgsv4hl_9bjzsm0000gn/T/claude-hostloop-plugins/972687fa7d66fd0a/skills/background-screenshot"
bash "$SKILL/scripts/capture.sh" "App Name" /tmp/bg.png
```

Then read the result with the Read tool:
```
Read("/tmp/bg.png")
```

---

## App name matching

Partial and case-insensitive. Use the shortest unambiguous name:

| Target | Pass as |
|---|---|
| Safari | `"Safari"` |
| Google Chrome | `"chrome"` |
| Microsoft Excel | `"excel"` |
| Microsoft Word | `"word"` |
| Finder | `"finder"` |
| Terminal / Terminale | `"terminal"` |
| Telegram Lite | `"telegram"` |

---

## Chrome (full page content via CDP)

`capture.sh` automatically tries CDP first for Chrome, falls back to Quartz if CDP is not available.

```bash
# Capture frontmost Chrome tab
bash "$SKILL/scripts/capture.sh" "chrome" /tmp/chrome.png

# Capture a specific tab by title keyword
bash "$SKILL/scripts/capture.sh" "chrome" /tmp/chrome.png --title "GitHub"

# Capture a specific tab by URL keyword
bash "$SKILL/scripts/capture.sh" "chrome" /tmp/chrome.png --url "notion.so"

# List all open tabs
bash "$SKILL/scripts/capture.sh" chrome --list
```

If CDP is not yet enabled, the output will say so and fall back to the Quartz toolbar capture. Tell the user to run `setup.sh` once.

---

## Other apps

```bash
# Capture Safari window containing "GitHub" in the title
bash "$SKILL/scripts/capture.sh" "Safari" /tmp/safari.png --title "GitHub"

# Capture second Excel window (index 1)
bash "$SKILL/scripts/capture.sh" "Excel" /tmp/excel.png 1

# List ALL apps and windows currently on screen
bash "$SKILL/scripts/capture.sh" --list
```

---

## First-time setup (run once)

```bash
bash "$SKILL/scripts/setup.sh"
```

This script:
1. Installs `pyobjc-framework-Quartz` if not present
2. Configures Chrome to start with remote debugging enabled
3. Opens the Screen Recording permission dialog if needed

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Blank white screenshot | Screen Recording permission denied | System Settings -> Privacy & Security -> Screen Recording -> enable Terminal |
| `No visible window found` | App name mismatch | Run `--list` to see exact names |
| CDP not available | Chrome not started with debug port | Run `setup.sh` once |
| Chrome shows only toolbar | CDP unavailable, Quartz fallback active | Run `setup.sh` to enable CDP |
| Wrong window captured | App has multiple windows | Use `--title` to filter, or pass window index |
| `pyobjc-framework-Quartz` not found | Package missing | Run `setup.sh` or `pip install pyobjc-framework-Quartz --break-system-packages` |
