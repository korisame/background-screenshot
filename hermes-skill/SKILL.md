---
name: background-screenshot
description: >
  Capture any macOS app window silently without bringing it to the foreground.
  Use this INSTEAD of asking the user to switch apps or focus a window.
  Works for any native macOS app (Finder, Safari, Terminal, Excel, Telegram, etc.)
  and captures full Chrome tab content via DevTools Protocol.
version: 1.0.0
author: korisame
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [macOS, Screenshot, Automation, Productivity, Utilities]
---

# Background Screenshot

Capture any macOS app window silently. No focus change, no workflow disruption.

Two capture engines:
- **Quartz API** -- all native macOS apps (Finder, Safari, Word, Excel, Terminal, etc.)
- **Chrome DevTools Protocol** -- full Chrome tab content. Requires Chrome with `--remote-debugging-port=9222` (run `setup.sh` once).

## When to Use

Use whenever you need to see what is displayed inside a specific app window without disrupting the user.
Never bring an app to the foreground just to screenshot it.

## Quick Reference

| Target | Command |
|---|---|
| Any native app | `bash "${HERMES_SKILL_DIR}/scripts/capture.sh" "App Name" /tmp/bg.png` |
| Chrome (CDP) | `bash "${HERMES_SKILL_DIR}/scripts/capture.sh" "chrome" /tmp/bg.png` |
| Chrome by title | `bash "${HERMES_SKILL_DIR}/scripts/capture.sh" "chrome" /tmp/bg.png --title "GitHub"` |
| Chrome by URL | `bash "${HERMES_SKILL_DIR}/scripts/capture.sh" "chrome" /tmp/bg.png --url "notion.so"` |
| List all windows | `bash "${HERMES_SKILL_DIR}/scripts/capture.sh" --list` |
| First-time setup | `bash "${HERMES_SKILL_DIR}/scripts/setup.sh"` |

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

Read the output file as an image. Successful capture shows actual app content. Failure gives blank white or an error on stdout.
