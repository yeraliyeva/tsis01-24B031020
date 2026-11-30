#!/usr/bin/env python3
"""Browser checks with headless Google Chrome. Standard library only, no network.

Run:  python3 tests/browser_check.py
      CHROME=/path/to/chrome python3 tests/browser_check.py

How it works:
  1. A small web server on a free local port serves src/ and tests/harness.html.
  2. Chrome opens the harness, which runs the tests inside iframes (see harness.html).
  3. Chrome prints the final page (--dump-dom) and we read the results from it.
The results are printed and saved to docs/evidence/browser-check.txt.
"""
import functools
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
HARNESS = ROOT / "tests" / "harness.html"
EVIDENCE = ROOT / "docs" / "evidence" / "browser-check.txt"
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Handler(SimpleHTTPRequestHandler):
    """Serves src/ as the site root, like htdocs on the host, plus the harness.

    src/ has to be the root because 404.html uses <base href="/">.
    """

    def translate_path(self, path):
        if path.split("?")[0] == "/tests/harness.html":
            return str(HARNESS)
        return super().translate_path(path)

    def log_message(self, *args):
        pass  # keep the test output clean


def dump_dom(chrome, url):
    """Open url in headless Chrome and return the HTML after the scripts have run."""
    profile = tempfile.mkdtemp(prefix="site-test-")
    command = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--user-data-dir=" + profile,  # empty profile: nothing stored from earlier runs
        "--lang=en-US",
        "--window-size=1400,900",
        "--hide-scrollbars",           # so an iframe 375 px wide has 375 px of room
        # Block everything except this computer, so the test never uses the network.
        "--disable-background-networking",
        "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
        "--virtual-time-budget=120000",
        "--dump-dom",
        url,
    ]
    try:
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=180)
    finally:
        # Chrome may still be closing its files, so ignore errors while deleting.
        shutil.rmtree(profile, ignore_errors=True)
    return done.stdout.decode("utf-8", errors="replace")


def run_harness(chrome):
    """Return the list of results written by the harness."""
    pages = ",".join(sorted(path.name for path in SRC.glob("*.html")))
    handler = functools.partial(Handler, directory=str(SRC))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)  # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = "http://127.0.0.1:%d/tests/harness.html?pages=%s" % (server.server_port, pages)
        dom = dump_dom(chrome, url)
    finally:
        server.shutdown()
        server.server_close()

    found = re.search(r'<pre id="results">(\[.*?)</pre>', dom, re.DOTALL)
    if not found:
        raise RuntimeError("the harness did not finish: no results in the page")
    return json.loads(html.unescape(found.group(1)))


def main():
    chrome = os.environ.get("CHROME", MAC_CHROME)
    try:
        results = run_harness(chrome)
    except (OSError, subprocess.TimeoutExpired, RuntimeError) as error:
        results = [{"status": "FAIL", "id": "SETUP", "name": "browser run",
                    "detail": str(error)}]

    lines = ["Browser check, " + datetime.now().strftime("%Y-%m-%d %H:%M"), ""]
    for result in results:
        line = "%-4s  %-5s  %s" % (result["status"], result["id"], result["name"])
        if result["detail"]:
            line += " -- " + result["detail"]
        lines.append(line)

    count = {status: sum(r["status"] == status for r in results)
             for status in ("PASS", "FAIL", "WARN")}
    lines += ["", "%(PASS)d passed, %(FAIL)d failed, %(WARN)d warning(s)" % count]

    report = "\n".join(lines) + "\n"
    print(report, end="")
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(report, encoding="utf-8")
    # No passed check at all also counts as a failure.
    return 1 if count["FAIL"] or not count["PASS"] else 0


if __name__ == "__main__":
    sys.exit(main())
