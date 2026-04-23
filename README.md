# background-screenshot

Capture any macOS application window silently in the background. No focus stealing, no workflow disruption.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/shaungori)

A [Claude Cowork](https://claude.ai) skill and standalone Python utility that leverages the macOS Quartz window server API to capture pixel-perfect screenshots of any app window **without** bringing it to the foreground.

---

## The problem

When an AI agent needs to inspect a running application (read a document, check a browser tab, look at a spreadsheet), the standard approach is to bring that window to the front, take a screenshot, then switch back. This is disruptive: it interrupts focus, triggers unwanted animations, and breaks multi-monitor workflows.

## The solution

macOS exposes all on-screen window metadata (including window IDs) through the `CGWindowListCopyWindowInfo` Quartz API without requiring the target window to be focused. Once you have the window ID, `screencapture -l <windowID>` captures it silently, at full resolution, with no visible side effects.

This tool wraps both steps into a single command.

---

## Features

- Zero focus stealing: target app never comes to the foreground
- Partial, case-insensitive app name matching (`"safari"` finds `"Safari"`)
- Intelligent window selection: largest visible, non-transparent window wins
- Multi-window support via index parameter
- Automatic fallback: lists all capturable apps when name not found
- Filters out invisible windows (`alpha = 0`) that would produce blank output
- Silent capture (`-x` flag suppresses shutter sound)
- Ships as a Claude Cowork `.skill` file: one drag-and-drop to install

---

## Requirements

| Requirement | Notes |
|---|---|
| macOS 12+ | Uses `CGWindowListCopyWindowInfo` + `screencapture -l` |
| Python 3.8+ | Tested on 3.11, 3.13 |
| `pyobjc-framework-Quartz` | Quartz bindings for Python |
| Screen Recording permission | Grant to Terminal / your Python process in System Settings -> Privacy & Security |

Install the Python dependency:

```bash
pip install pyobjc-framework-Quartz --break-system-packages
```

---

## Install as a Claude Cowork skill

Download [`background-screenshot.skill`](./background-screenshot.skill) and drag it into Claude Cowork.

Once installed, Claude will automatically use it whenever it needs to inspect a background window, for example: "check what's open in Safari without switching to it", "read the Excel file in the background", or "screenshot that app without interrupting me".

---

## Standalone usage

```bash
python scripts/window_screenshot.py "App Name" output.png [window_index]
```

### Examples

```bash
# Capture Safari's main window (silent, no focus change)
python scripts/window_screenshot.py "Safari" ~/Desktop/safari_shot.png

# Capture Microsoft Excel
python scripts/window_screenshot.py "Excel" /tmp/excel.png

# Capture the second Chrome window (index 1)
python scripts/window_screenshot.py "Chrome" /tmp/chrome_2.png 1

# App name not found? Get a list of all capturable apps
python scripts/window_screenshot.py "typo" /tmp/x.png
# Output:
#   Error: no visible window found for app 'typo'.
#   Apps with visible windows right now:
#     Finder
#     Google Chrome
#     Safari
#     ...
```

---

## How it works

```
1. CGWindowListCopyWindowInfo()
   Enumerates every window on the display, including background ones.
   Returns metadata: owner name, window ID, bounds, layer, alpha.

2. Filter and rank
   Drop windows with area < 5000 px2 (icons, decorations).
   Drop windows with alpha < 0.1 (invisible, would produce blank output).
   Sort by area descending: largest visible window = best candidate.

3. screencapture -l <windowID> -x <output.png>
   -l captures by window ID with no focus change required.
   -x suppresses the camera shutter sound.
   Output is a lossless PNG at the window's native resolution.
```

---

## Limitations

| App / Scenario | Behavior |
|---|---|
| **Google Chrome** | Only the menu bar strip (~1800x39) is exposed via CGWindow. Chrome's page renderer uses a private GPU compositor layer not visible to this API. |
| **DRM-protected content** | macOS blocks window capture for protected streams (Netflix, Apple TV+, etc.). Output will be black. |
| **Screen Recording denied** | Output is solid white. Grant permission in System Settings -> Privacy & Security -> Screen Recording. |
| **Minimized windows** | Minimized windows report `alpha = 0` and are skipped. |

---

## License

MIT (c) 2026 Shaun Gioele
