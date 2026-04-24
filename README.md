# background-screenshot

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/shaungori)

Capture any macOS application window silently in the background. No focus stealing, no workflow disruption.

A standalone Python utility and agent skill for [Claude Cowork](https://claude.ai), [Hermes](https://github.com/NousResearch/hermes-agent), and [OpenClaw](https://github.com/openclaw/openclaw).

![demo](demo.gif)

Two capture engines depending on the target:
- **Quartz API** for all native macOS apps (Finder, Safari, Word, Excel, Terminal, etc.)
- **Chrome DevTools Protocol (CDP)** for Chrome — captures actual page content, not just the toolbar. Falls back to Quartz automatically if CDP is not available.

---

## Quick start

```bash
git clone https://github.com/korisame/background-screenshot
cd background-screenshot

# One-time setup (installs dependencies, enables Chrome debugging)
bash scripts/setup.sh

# Capture any app
bash scripts/capture.sh "Safari" ~/Desktop/safari.png
bash scripts/capture.sh "excel" ~/Desktop/excel.png
bash scripts/capture.sh "chrome" ~/Desktop/chrome.png

# See all available apps and windows
bash scripts/capture.sh --list
```

---

## Install as an AI agent skill

Once installed, the agent uses this automatically whenever it needs to inspect a background app — no more focus stealing.

### Claude Cowork

Download [`background-screenshot.skill`](./background-screenshot.skill) and drag it into Claude Cowork.

### Hermes

```bash
cp -r hermes-skill ~/.hermes/skills/macos/background-screenshot
```

Or install directly from this repo:

```bash
hermes skills install github:korisame/background-screenshot#hermes-skill
```

### OpenClaw

```bash
cp -r openclaw-skill ~/.openclaw/skills/background-screenshot
```

Or via ClawHub CLI (once listed):

```bash
openclaw skills install background-screenshot
```

---

## Features

- Zero focus stealing: target app never comes to the foreground
- Partial, case-insensitive app name matching (`"safari"` finds `"Safari"`)
- Chrome DevTools Protocol support: captures actual web page content for Chrome tabs
- Automatic CDP fallback to Quartz if Chrome debug port is not available
- Filter by window title (`--title "keyword"`) for apps with many windows
- Filter Chrome tabs by URL (`--url "github.com"`)
- `--list` mode: shows all apps, windows, and Chrome tab titles at once
- Auto-installs `pyobjc-framework-Quartz` if not present
- Silent capture (no shutter sound)
- Works with Hermes, OpenClaw, and Claude Cowork

---

## Requirements

| Requirement | Notes |
|---|---|
| macOS 12+ | Uses `CGWindowListCopyWindowInfo` + `screencapture -l` |
| Python 3.8+ | Tested on 3.11, 3.13 |
| `pyobjc-framework-Quartz` | Auto-installed by `setup.sh` and `capture.sh` |
| Screen Recording permission | Grant to Terminal in System Settings -> Privacy & Security |

---

## Usage

### All apps (Quartz engine)

```bash
# Capture frontmost / largest window
bash scripts/capture.sh "App Name" output.png

# Filter by window title
bash scripts/capture.sh "Safari" output.png --title "GitHub"

# Capture second window (index 1)
bash scripts/capture.sh "Excel" output.png 1

# List all apps and windows
bash scripts/capture.sh --list
```

### Chrome (CDP engine with Quartz fallback)

```bash
# Capture frontmost Chrome tab
bash scripts/capture.sh "chrome" output.png

# Capture specific tab by title
bash scripts/capture.sh "chrome" output.png --title "GitHub"

# Capture specific tab by URL
bash scripts/capture.sh "chrome" output.png --url "notion.so"

# List all Chrome tabs
bash scripts/capture.sh chrome --list
```

### Enable Chrome CDP (run once)

CDP gives full-page captures beyond the visible viewport. Requires Chrome to start with remote debugging enabled:

```bash
bash scripts/setup.sh
```

Or manually:

```bash
open -a "Google Chrome" --args --remote-debugging-port=9222
```

---

## How it works

```
Quartz path:
  1. CGWindowListCopyWindowInfo() enumerates every window on the display
  2. Filter by app name, min area (>=5000px2), alpha (>=0.1)
  3. Sort by area desc: largest visible window = best candidate
  4. screencapture -l <windowID> -x output.png
     (-l = capture by ID without focus, -x = no shutter sound)

CDP path (Chrome):
  1. GET http://localhost:9222/json -- list all Chrome tabs
  2. Filter by title or URL keyword
  3. WebSocket connect to tab's debugger URL
  4. Send Page.captureScreenshot (captureBeyondViewport: true)
  5. Decode base64 PNG response and save
```

---

## Scripts

| Script | Purpose |
|---|---|
| `scripts/capture.sh` | Universal entry point -- routes Chrome to CDP, others to Quartz |
| `scripts/window_screenshot.py` | Quartz-based capture for all native macOS apps |
| `scripts/capture_chrome.py` | CDP-based capture for Chrome tabs |
| `scripts/setup.sh` | One-time setup: install deps, enable Chrome debugging, check permissions |

---

## Agent skill directories

| Directory | For |
|---|---|
| `hermes-skill/` | Hermes agent (`~/.hermes/skills/`) |
| `openclaw-skill/` | OpenClaw agent (`~/.openclaw/skills/`) |
| `SKILL.md` + `.skill` | Claude Cowork |

---

## Limitations

| Scenario | Behavior |
|---|---|
| Chrome without CDP | Falls back to Quartz (captures full Chrome window including page) |
| DRM content (Netflix, etc.) | macOS blocks capture; output is black |
| Screen Recording denied | Output is solid white |
| Minimized windows | Skipped (alpha = 0) |

---

## License

MIT (c) 2026 Shaun Gori
