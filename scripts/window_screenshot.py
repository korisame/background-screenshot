#!/usr/bin/env python3
"""
window_screenshot.py — Capture a macOS app window without bringing it to the foreground.

Usage:
    python window_screenshot.py "App Name" output.png [window_index]
    python window_screenshot.py --list
    python window_screenshot.py "App Name" output.png --title "keyword"

    App Name      : partial, case-insensitive match against the app owner name
    output.png    : destination path for the PNG screenshot
    window_index  : 0 (default) = largest visible window; 1, 2, ... for others
    --list        : print all apps and windows currently on screen, then exit
    --title TEXT  : also filter by window title containing TEXT (case-insensitive)

Requirements:
    - macOS only
    - Screen Recording permission for Terminal / Python process
      (System Settings -> Privacy & Security -> Screen Recording)
    - pyobjc-framework-Quartz:
        pip install pyobjc-framework-Quartz --break-system-packages
"""

import sys
import subprocess

_MIN_AREA  = 5000   # filters tiny icons / decorations (e.g. 64x64 favicons)
_MIN_ALPHA = 0.1    # filters invisible windows (alpha=0 gives blank screenshots)


def _quartz():
    try:
        import Quartz
        return Quartz
    except ImportError:
        print("Error: pyobjc-framework-Quartz is required.")
        print("Install: pip install pyobjc-framework-Quartz --break-system-packages")
        sys.exit(1)


def list_windows():
    """Return all candidate windows as (area, wid, owner, title, w, h, layer)."""
    Q = _quartz()
    info = Q.CGWindowListCopyWindowInfo(
        Q.kCGWindowListOptionAll | Q.kCGWindowListExcludeDesktopElements,
        Q.kCGNullWindowID,
    )
    windows = []
    for w in info:
        wid    = w.get("kCGWindowNumber")
        owner  = w.get("kCGWindowOwnerName", "")
        title  = w.get("kCGWindowName", "") or ""
        layer  = w.get("kCGWindowLayer", 999)
        alpha  = w.get("kCGWindowAlpha", 1.0)
        bounds = w.get("kCGWindowBounds", {})
        width  = int(bounds.get("Width", 0))
        height = int(bounds.get("Height", 0))
        area   = width * height
        if wid and area >= _MIN_AREA and alpha >= _MIN_ALPHA:
            windows.append((area, wid, owner, title, width, height, layer))
    return windows


def find_windows(app_name, title_filter=None):
    """Return matching windows sorted by area desc (largest = best candidate)."""
    needle = app_name.lower()
    results = [w for w in list_windows() if needle in w[2].lower()]
    if title_filter:
        tf = title_filter.lower()
        results = [w for w in results if tf in w[3].lower()]
    results.sort(key=lambda w: (-w[0], w[6]))
    return results


def cmd_list():
    """Print all apps and their visible windows."""
    windows = list_windows()
    windows.sort(key=lambda w: (w[2].lower(), -w[0]))
    current_app = None
    for area, wid, owner, title, width, height, layer in windows:
        if owner != current_app:
            print(f"\n{owner}")
            current_app = owner
        label = f'"{title}"' if title else "(no title)"
        print(f"  wid={wid}  {width}x{height}  layer={layer}  {label}")


def capture_window(app_name, output_path, window_index=0, title_filter=None):
    matches = find_windows(app_name, title_filter)

    if not matches:
        qualifier = f' with title containing "{title_filter}"' if title_filter else ""
        print(f"Error: no visible window found for app '{app_name}'{qualifier}.\n")
        print("Apps with visible windows right now (run --list for details):")
        seen = set()
        for w in sorted(list_windows(), key=lambda x: x[2].lower()):
            if w[2] not in seen:
                print(f"  {w[2]}")
                seen.add(w[2])
        sys.exit(1)

    if window_index >= len(matches):
        print(f"Warning: window_index={window_index} out of range "
              f"({len(matches)} window(s) found). Using 0.")
        window_index = 0

    area, wid, owner, title, width, height, layer = matches[window_index]

    result = subprocess.run(
        ["screencapture", "-l", str(wid), "-x", output_path],
        capture_output=True, text=True,
    )

    if result.returncode != 0:
        print(f"screencapture error: {result.stderr.strip()}")
        sys.exit(1)

    label = f'"{title}"' if title else "(no title)"
    print(f"OK  app='{owner}'  window={label}  wid={wid}  size={width}x{height}")
    print(f"    saved -> {output_path}")
    return output_path


def main():
    args = sys.argv[1:]

    if not args or "--help" in args or "-h" in args:
        print(__doc__)
        sys.exit(0)

    if args[0] == "--list":
        cmd_list()
        sys.exit(0)

    if len(args) < 2:
        print("Usage: window_screenshot.py 'App Name' output.png [window_index] [--title KEYWORD]")
        sys.exit(1)

    app_name     = args[0]
    output_path  = args[1]
    window_index = 0
    title_filter = None

    i = 2
    while i < len(args):
        if args[i] == "--title" and i + 1 < len(args):
            title_filter = args[i + 1]
            i += 2
        else:
            try:
                window_index = int(args[i])
            except ValueError:
                print(f"Unknown argument: {args[i]}")
                sys.exit(1)
            i += 1

    capture_window(app_name, output_path, window_index, title_filter)


if __name__ == "__main__":
    main()
