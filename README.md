# background-screenshot

A [Claude Cowork](https://claude.ai) skill that captures a macOS app window **without bringing it to the foreground**, so your workspace is never disrupted.

## Why

When Claude uses `computer-use` to look at an app, it normally has to bring that window to the foreground — interrupting whatever you're doing. This skill bypasses that by using macOS's `CGWindowListCopyWindowInfo` API to find the window ID, then `screencapture -l <windowID>` to capture it silently in the background.

Works on any native macOS app (Safari, Finder, Word, Telegram, etc.). Chrome exposes only its menu bar strip via this API due to its custom rendering pipeline.

## Requirements

- macOS only
- Python 3.8+
- `pyobjc-framework-Quartz` Python package:
  ```
  pip install pyobjc-framework-Quartz --break-system-packages
  ```
- **Screen Recording** permission for the process running Python  
  (System Settings → Privacy & Security → Screen Recording)

## Install as a Cowork skill

Download [`background-screenshot.skill`](./background-screenshot.skill) and drag it into Claude Cowork.

## Standalone usage

```bash
python scripts/window_screenshot.py "App Name" output.png [window_index]
```

**Examples:**
```bash
# Capture the frontmost Safari window (without focusing it)
python scripts/window_screenshot.py "Safari" /tmp/safari.png

# Capture the second Chrome window
python scripts/window_screenshot.py "Chrome" /tmp/chrome.png 1

# List available apps if app name isn't found
python scripts/window_screenshot.py "unknown" /tmp/x.png
```

## How it works

1. Calls `CGWindowListCopyWindowInfo` to enumerate all windows on the system
2. Filters by app name (partial, case-insensitive match), minimum area (≥5000 px²), and alpha (≥0.1 — skips invisible/transparent windows)
3. Sorts by area descending so the largest visible window is selected by default
4. Calls `screencapture -l <windowID> -x <output>` — the `-l` flag captures by window ID without focusing, `-x` suppresses the shutter sound

## Limitations

- **Chrome**: only the menu bar strip is accessible via this API. Chrome's page content uses a private compositor and isn't exposed as a standard CGWindow.
- **DRM content** (e.g. Netflix in a browser): macOS blocks window capture for protected content.
- **Blank output**: if the screenshot is solid white, check Screen Recording permission.

## License

MIT
