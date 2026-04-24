---
name: background-screenshot
description: Capture any macOS app window silently without bringing it to the foreground. Use this INSTEAD of asking the user to switch apps or focus a window. Works for any native macOS app and captures full Chrome tab content via DevTools Protocol.
metadata: {"openclaw": {"os": ["darwin"], "emoji": "📸", "homepage": "https://github.com/korisame/background-screenshot"}}
---

# Background Screenshot

Capture any macOS app window silently. No focus change, no workflow disruption.

Two capture engines:
- **Quartz API** -- all native macOS apps (Finder, Safari, Word, Excel, Terminal, etc.)
- **Chrome DevTools Protocol** -- full Chrome tab content. Run `setup.sh` once to enable.

## When to Use

Use whenever you need to see what is displayed inside a specific app window.
Never bring an app to the foreground just to screenshot it.

## Quick Reference

| Target | Command |
|---|---|
| Any native app | `bash "{baseDir}/scripts/capture.sh" "App Name" /tmp/bg.png` |
| Chrome (CDP) | `bash "{baseDir}/scripts/capture.sh" "chrome" /tmp/bg.png` |
| Chrome by title | `bash "{baseDir}/scripts/capture.sh" "chrome" /tmp/bg.png --title "GitHub"` |
| Chrome by URL | `bash "{baseDir}/scripts/capture.sh" "chrome" /tmp/bg.png --url "notion.so"` |
| List all windows | `bash "{baseDir}/scripts/capture.sh" --list` |
| First-time setup | `bash "{baseDir}/scripts/setup.sh"` |

App name matching is partial and case-insensitive.

## Procedure

1. Run the capture command.
2. Read the output image file.
3. If blank white: Screen Recording permission missing. Run `setup.sh`.
4. If app not found: run `--list` to see exact names.

## Pitfalls

- Blank white: Screen Recording denied. Run `setup.sh`.
- No visible window found: wrong app name. Run `--list`.
- Chrome shows only toolbar: CDP unavailable. Run `setup.sh`.
- Wrong window: use `--title` keyword or pass window index (0, 1, 2...).

## Verification

Read the output file as an image. Successful capture shows actual app content.
