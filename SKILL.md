---
name: background-screenshot
description: >
  Capture a screenshot of a specific macOS app window without bringing it to
  the foreground, so the user's workspace is never disrupted. Use this skill
  whenever you need to inspect or read content from an app running in the
  background — Chrome, Safari, Finder, or any native macOS app — without
  switching focus. Trigger on "screenshot of [app] without switching",
  "capture [app] in background", "take a screenshot without interrupting me",
  "don't switch to [app] just screenshot it", or any time you'd otherwise
  use computer-use just to bring an app forward to read its contents.
---

# Background Screenshot

Capture a macOS app window **without** bringing it to the foreground.

## Why this matters

The normal computer-use screenshot captures whatever is currently visible on
screen, which means you have to bring the target app to the foreground first —
disrupting whatever the user is doing. This skill uses macOS's
`CGWindowListCopyWindowInfo` API + `screencapture -l <windowID>` to reach
directly into a background window, completely bypassing that constraint.

## Requirements

- macOS only (uses Quartz and `screencapture`)
- **Screen Recording** permission must be granted to the process running Python
  (System Settings → Privacy & Security → Screen Recording). If the screenshot
  comes out black, this permission is missing.
- `pyobjc-framework-Quartz` Python package. Install once with:
  ```
  pip install pyobjc-framework-Quartz
  ```

## How to use

### Basic capture

```bash
python <skill_dir>/scripts/window_screenshot.py "App Name" /tmp/bg_shot.png
```

- **App Name** — partial, case-insensitive match (e.g. `"Chrome"` matches
  `"Google Chrome"`).
- The script picks the most prominent (lowest-layer, largest) matching window.
- Output is a standard PNG.

### Multiple windows of the same app

Pass a `window_index` to reach secondary windows (0 = most prominent):

```bash
python <skill_dir>/scripts/window_screenshot.py "Google Chrome" /tmp/bg_shot.png 1
```

### Reading the result

After running the script, use the `Read` tool on the output path to view the
screenshot inline and proceed with your analysis.

### If the app isn't found

The script prints a list of every app with a currently-visible window, so you
can identify the exact name to pass.

## Step-by-step workflow

1. Identify the app name from the user's request.
2. Run the script (substitute `<skill_dir>` with this skill's actual directory
   path, which you can find from the skill metadata):
   ```bash
   python <skill_dir>/scripts/window_screenshot.py "App Name" /tmp/bg_shot.png
   ```
3. Check the output — it prints the resolved app name, window ID, and
   dimensions so you can confirm you got the right window.
4. `Read` the PNG file to view it.
5. Continue your task using what you see, without ever having disturbed the
   user's foreground app.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `No visible window found` | App not running, or name mismatch | Use the printed list to find the exact name |
| Screenshot is solid black | Screen Recording permission denied | Grant permission in System Settings → Privacy & Security → Screen Recording |
| `pyobjc-framework-Quartz` not found | Package not installed | `pip install pyobjc-framework-Quartz` |
| Wrong window captured | App has multiple windows | Pass `window_index=1`, `2`, etc. |
