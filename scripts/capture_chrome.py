#!/usr/bin/env python3
"""
capture_chrome.py — Full-page Chrome tab screenshot via Chrome DevTools Protocol (CDP).

This captures the actual web content of a Chrome tab, not just the toolbar strip.
No focus change. Chrome stays in the background.

Usage:
    python capture_chrome.py output.png
    python capture_chrome.py output.png --title "GitHub"
    python capture_chrome.py output.png --url "github.com"
    python capture_chrome.py output.png 1              # second tab
    python capture_chrome.py --list                    # list all open tabs

Requirements:
    Chrome must be running with remote debugging enabled.
    Run setup.sh once to configure this permanently, or launch Chrome manually with:
        open -a "Google Chrome" --args --remote-debugging-port=9222
"""

import base64
import hashlib
import json
import socket
import struct
import sys
import urllib.error
import urllib.request

CDP_HOST = "localhost"
CDP_PORT = 9222


# ---------------------------------------------------------------------------
# CDP REST layer
# ---------------------------------------------------------------------------

def get_tabs():
    """Return list of open Chrome tabs via CDP REST API, or None if CDP is unavailable."""
    try:
        resp = urllib.request.urlopen(f"http://{CDP_HOST}:{CDP_PORT}/json", timeout=2)
        return json.loads(resp.read())
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Minimal WebSocket client (stdlib only, no external deps)
# ---------------------------------------------------------------------------

def _ws_connect(host, port, path):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(15)
    sock.connect((host, port))

    raw_key = b"background-screenshot-cdp"
    key = base64.b64encode(raw_key).decode()

    handshake = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}:{port}\r\n"
        f"Upgrade: websocket\r\n"
        f"Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        f"Sec-WebSocket-Version: 13\r\n\r\n"
    )
    sock.sendall(handshake.encode())

    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(4096)
        if not chunk:
            raise ConnectionError("WebSocket handshake failed")
        buf += chunk

    return sock


def _ws_send(sock, payload: dict):
    data = json.dumps(payload).encode()
    length = len(data)
    mask = b"\x00\x00\x00\x00"
    if length <= 125:
        header = struct.pack("BB", 0x81, 0x80 | length)
    elif length <= 65535:
        header = struct.pack("!BBH", 0x81, 0xFE, length)
    else:
        header = struct.pack("!BBQ", 0x81, 0xFF, length)
    sock.sendall(header + mask + data)


def _ws_recv_message(sock):
    """Read one complete WebSocket message, handling fragmented frames."""
    full_payload = b""
    while True:
        hdr = _recv_exact(sock, 2)
        fin    = (hdr[0] & 0x80) != 0
        opcode = hdr[0] & 0x0F
        masked = (hdr[1] & 0x80) != 0
        length = hdr[1] & 0x7F

        if length == 126:
            length = struct.unpack("!H", _recv_exact(sock, 2))[0]
        elif length == 127:
            length = struct.unpack("!Q", _recv_exact(sock, 8))[0]

        if masked:
            mask_key = _recv_exact(sock, 4)

        raw = _recv_exact(sock, length)
        if masked:
            raw = bytes(b ^ mask_key[i % 4] for i, b in enumerate(raw))

        full_payload += raw
        if fin:
            break

    if opcode in (0x01, 0x00):  # text or continuation
        return json.loads(full_payload.decode())
    return None  # binary / ping / pong — skip


def _recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Connection closed")
        buf += chunk
    return buf


# ---------------------------------------------------------------------------
# Screenshot logic
# ---------------------------------------------------------------------------

def _screenshot_via_cdp(ws_debugger_url, output_path):
    """Send Page.captureScreenshot over CDP WebSocket and save the result."""
    url = ws_debugger_url.replace("ws://", "")
    if "/" in url:
        host_port, path = url.split("/", 1)
        path = "/" + path
    else:
        host_port, path = url, "/"

    host, port = (host_port.split(":") + ["9222"])[:2]
    port = int(port)

    sock = _ws_connect(host, port, path)
    try:
        _ws_send(sock, {
            "id": 1,
            "method": "Page.captureScreenshot",
            "params": {"format": "png", "captureBeyondViewport": True},
        })

        # Read messages until we get the response for id=1
        for _ in range(20):
            msg = _ws_recv_message(sock)
            if msg and msg.get("id") == 1:
                png_b64 = msg.get("result", {}).get("data")
                if png_b64:
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(png_b64))
                    return True
    finally:
        sock.close()

    return False


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def capture_tab(output_path, url_filter=None, title_filter=None, tab_index=0):
    tabs = get_tabs()

    if tabs is None:
        print("CDP not available on port 9222.")
        print("Run:  bash <skill_dir>/scripts/setup.sh  to enable Chrome debugging.")
        print("Or launch Chrome manually with:")
        print("  open -a 'Google Chrome' --args --remote-debugging-port=9222")
        return False

    page_tabs = [t for t in tabs if t.get("type") == "page"]

    if url_filter:
        page_tabs = [t for t in page_tabs
                     if url_filter.lower() in t.get("url", "").lower()]
    if title_filter:
        page_tabs = [t for t in page_tabs
                     if title_filter.lower() in t.get("title", "").lower()]

    if not page_tabs:
        qualifier = ""
        if url_filter:
            qualifier += f' matching url "{url_filter}"'
        if title_filter:
            qualifier += f' matching title "{title_filter}"'
        print(f"No Chrome tabs found{qualifier}.\n")
        print("Open tabs:")
        all_page_tabs = [t for t in (get_tabs() or []) if t.get("type") == "page"]
        for t in all_page_tabs:
            print(f"  [{t.get('title', '')}]  {t.get('url', '')}")
        return False

    if tab_index >= len(page_tabs):
        tab_index = 0

    tab = page_tabs[tab_index]
    ws_url = tab.get("webSocketDebuggerUrl", "")

    if not ws_url:
        print("Tab has no WebSocket debugger URL (may be attached to another DevTools session).")
        return False

    print(f"Capturing Chrome tab: [{tab.get('title', '')}]")
    print(f"URL: {tab.get('url', '')}")

    ok = _screenshot_via_cdp(ws_url, output_path)
    if ok:
        print(f"    saved -> {output_path}")
    else:
        print("CDP screenshot failed.")
    return ok


def cmd_list():
    tabs = get_tabs()
    if tabs is None:
        print("CDP not available. Chrome is not running with --remote-debugging-port=9222.")
        return
    page_tabs = [t for t in tabs if t.get("type") == "page"]
    if not page_tabs:
        print("No open tabs.")
        return
    for i, t in enumerate(page_tabs):
        print(f"[{i}] {t.get('title', '(no title)')}")
        print(f"     {t.get('url', '')}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    args = sys.argv[1:]

    if not args or "--help" in args or "-h" in args:
        print(__doc__)
        sys.exit(0)

    if args[0] == "--list":
        cmd_list()
        sys.exit(0)

    output_path  = args[0]
    url_filter   = None
    title_filter = None
    tab_index    = 0

    i = 1
    while i < len(args):
        if args[i] == "--url" and i + 1 < len(args):
            url_filter = args[i + 1]; i += 2
        elif args[i] == "--title" and i + 1 < len(args):
            title_filter = args[i + 1]; i += 2
        else:
            try:
                tab_index = int(args[i])
            except ValueError:
                print(f"Unknown argument: {args[i]}")
                sys.exit(1)
            i += 1

    ok = capture_tab(output_path, url_filter, title_filter, tab_index)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
