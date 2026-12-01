"""Find a Chromium binary and the flags every headless run must use.

Shared by tests/browser_check.py and tools/build_pdf.py. Order: $CHROME, the Chromium that
Playwright caches (no install prompts), then the system Google Chrome. Every launch is headless
with its own throw-away profile, so no window, first-run or keychain dialog can appear.
"""
import os
import pathlib

FLAGS = [
    "--headless",
    "--no-first-run",
    "--no-default-browser-check",
    "--use-mock-keychain",
    "--password-store=basic",
    "--disable-features=Translate",
    "--disable-gpu",
]


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    cache = pathlib.Path.home() / "Library" / "Caches" / "ms-playwright"
    candidates = sorted(cache.glob("chromium-*/chrome-mac*/*.app/Contents/MacOS/*"))
    candidates += sorted((pathlib.Path.home() / ".cache" / "ms-playwright").glob("chromium-*/chrome-linux*/chrome"))
    if candidates:
        return str(candidates[-1])  # newest cached build
    return "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def command(profile_dir, *extra):
    """Full command line: binary, safe flags, a private profile, then the caller's arguments."""
    return [find_chrome(), *FLAGS, "--user-data-dir=" + str(profile_dir), *extra]


if __name__ == "__main__":
    # Prints the full command as JSON, so non-Python scripts (tests/live_check.mjs) use the same flags.
    import json
    import sys

    print(json.dumps(command(sys.argv[1], *sys.argv[2:])))
