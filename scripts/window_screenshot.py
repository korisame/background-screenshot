#!/usr/bin/env python3
"""
window_screenshot.py — Capture a macOS app window without bringing it to the foreground.

Usage:
    python window_screenshot.py "App Name" output.png [window_index]

    App Name      : partial, case-insensitive match against the app's owner name
    output.png    : destination path for the PNG screenshot
    window_index  : 0 (default) = largest window; 1, 2, ... for others

Requirements:
    - macOS only
    - Screen Recording permission granted to the terminal / Python process
      (System Settings → Privacy & Security → Screen Recording)
    - pyobjc-framework-Quartz:
        pip install pyobjc-framework-Quartz --break-system-packages
"""

import sys
import subprocess

# Minimum window area to consider (filters out tiny icons / decorations like 64×64 favicons)
_MIN_AREA = 5000
# Minimum alpha to consider (windows with alpha=0 are invisible — screencapture gives blank output)
_MIN_ALPHA = 0.1


def list_windows():
    """Return a list of (area, window_id, owner, title, width, height, layer) for candidate windows."""
    try:
        import Quartz
    except ImportError:
        print("Error: pyobjc-framework-Quartz is required.")
        print("Install with:  pip install pyobjc-framework-Quartz --break-system-packages")
        sys.exit(1)

    info = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionAll | Quartz.kCGWindowListExcludeDesktopElements,
        Quartz.kCGNullWindowID,
    )
    windows = []
    for w in info:
        wid    = w.get("kCGWindowNumber")
        owner  = w.get("kCGWindowOwnerName", "")
        title  = w.get("kCGWindowName", "")
        layer  = w.get("kCGWindowLayer", 999)
        bounds = w.get("kCGWindowBounds", {})
        width  = int(bounds.get("Width", 0))
        height = int(bounds.get("Height", 0))
        area   = width * height
        alpha = w.get("kCGWindowAlpha", 1.0)
        if wid and area >= _MIN_AREA and alpha >= _MIN_ALPHA:
            windows.append((area, wid, owner, title, width, height, layer))
    return windows


def find_windows_for_app(app_name):
    """Return matching windows sorted largest-first (best candidate at index 0)."""
    needle  = app_name.lower()
    matches = [w for w in list_windows() if needle in w[2].lower()]
    # Sort: largest area first; ties broken by lower layer (closer to normal window level)
    matches.sort(key=lambda w: (-w[0], w[6]))
    return matches


def capture_window(app_name, output_path, window_index=0):
    matches = find_windows_for_app(app_name)

    if not matches:
        print(f"Error: no visible window found for app '{app_name}'.\n")
        print("Apps with visible windows right now:")
        seen = set()
        for w in sorted(list_windows(), key=lambda x: x[2].lower()):
            if w[2] not in seen:
                print(f"  {w[2]}")
                seen.add(w[2])
        sys.exit(1)

    if window_index >= len(matches):
        print(f"Warning: window_index={window_index} out of range "
              f"({len(matches)} window(s) found). Using index 0.")
        window_index = 0

    area, wid, owner, title, width, height, layer = matches[window_index]

    # -x suppresses the shutter sound; -l captures by window ID without focusing
    result = subprocess.run(
        ["screencapture", "-l", str(wid), "-x", output_path],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"screencapture failed: {result.stderr.strip()}")
        sys.exit(1)

    print(f"OK  app='{owner}'  title='{title}'  wid={wid}  "
          f"size={width}x{height}  layer={layer}")
    print(f"    saved → {output_path}")
    return output_path


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    app_name     = sys.argv[1]
    output_path  = sys.argv[2]
    window_index = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    capture_window(app_name, output_path, window_index)


if __name__ == "__main__":
    main()
