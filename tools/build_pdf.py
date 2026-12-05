"""Build submission/01_Report.pdf and submission/03_AI_Evidence.pdf from the Markdown/CSV sources.

The PDFs are generated, never edited by hand, so they always say the same as docs/ and ai/.
Needs Node (npx, for the `marked` Markdown converter) and Chromium/Chrome (headless print, see tools/browser.py).
Usage: python3 tools/build_pdf.py
"""
import csv
import json
import pathlib
import posixpath
import re
import subprocess
import tempfile

import browser  # tools/browser.py: Chromium path + headless-only flags

ROOT = pathlib.Path(__file__).resolve().parent.parent

CSS = """
body{font:11pt/1.5 Georgia,"Times New Roman",serif;color:#2a211b;margin:0}
h1{font-size:21pt;color:#8a3b1f;margin:0 0 4pt} h2{font-size:14.5pt;color:#8a3b1f;border-bottom:1px solid #d9c9b6;
padding-bottom:2pt;margin-top:16pt;break-after:avoid} h3{font-size:12pt;break-after:avoid}
table{border-collapse:collapse;width:100%;font:8.5pt/1.35 -apple-system,Helvetica,Arial,sans-serif;margin:6pt 0}
th,td{border:1px solid #d9c9b6;padding:3pt 4pt;vertical-align:top;text-align:left} th{background:#f3ebe0} tr{break-inside:avoid}
code{font:8.5pt Menlo,monospace;background:#f6f1ea} pre{background:#f6f1ea;padding:6pt;font-size:7.5pt;white-space:pre-wrap;word-break:break-word}
pre code{background:none} img{max-width:100%;max-height:520px;break-inside:avoid} .part{break-before:page}
.cover{text-align:center;padding-top:180pt} .cover p{font-size:13pt}
@page{size:A4;margin:16mm 15mm}
"""


def csv_table(path):
    rows = list(csv.reader(path.open(encoding="utf-8")))
    esc = lambda s: s.replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * len(rows[0])]
    lines += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows[1:]]
    return "\n".join(lines)


REPO = "https://github.com/yeraliyeva/tsis01-24B031020/blob/v1.0/"
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\((?!https?:|#|mailto:)([^)\s]+)\)")


def fix_links(md, base):
    """Images are embedded from local files; text links point to the tagged release on GitHub,
    so the PDF never contains local file paths."""
    folder = base.relative_to(ROOT).as_posix()
    md = LINK.sub(lambda m: "[%s](%s%s)" % (m.group(1), REPO, posixpath.normpath(posixpath.join(folder, m.group(2)))), md)
    return md.replace("](diagrams/", f"]({(base / 'diagrams').as_uri()}/").replace(
        "](evidence/", f"]({(base / 'evidence').as_uri()}/")


def to_pdf(parts, out, title):
    md = "\n\n".join(f'<div class="part"></div>\n\n{p}' if i else p for i, p in enumerate(parts))
    with tempfile.TemporaryDirectory() as tmp:
        # marked writes to a file: Node may cut piped stdout at 64 KB when it exits
        source, converted = pathlib.Path(tmp) / "in.md", pathlib.Path(tmp) / "out.html"
        source.write_text(md, encoding="utf-8")
        subprocess.run(["npx", "-y", "marked@15.0.12", "--gfm", "-i", str(source), "-o", str(converted)],
                       check=True, capture_output=True)
        html = converted.read_text(encoding="utf-8")
        page = pathlib.Path(tmp) / "report.html"
        page.write_text(f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
                        f"<style>{CSS}</style></head><body>{html}</body></html>", encoding="utf-8")
        subprocess.run(browser.command(f"{tmp}/profile", "--no-pdf-header-footer", "--allow-file-access-from-files",
                                       f"--print-to-pdf={out}", page.as_uri()), check=True, capture_output=True)
    print("wrote", out.relative_to(ROOT))


def main():
    docs, sub = ROOT / "docs", ROOT / "submission"
    group = json.loads((ROOT / "submission.json").read_text("utf-8"))["group"]
    info = (
        '<div class="cover">\n\n# TSIS #01: Personal website\n\n'
        f"Anel Yeraliyeva · 24B031020 · group {group} · Software Engineering, KBTU\n\n"
        "Repository: https://github.com/yeraliyeva/tsis01-24B031020 (release tag v1.0)\n\n</div>"
    )
    report = [info]
    for f in sorted(docs.glob("0*.md")):
        if f.name.startswith("05_"):
            continue  # the AI review goes into 03_AI_Evidence.pdf, and a short pointer below
        report.append(fix_links(f.read_text("utf-8"), docs))
        if f.name.startswith("01_"):
            report.append("# Appendix to T1: requirements.csv\n\n" + csv_table(docs / "requirements.csv"))
        if f.name.startswith("04_"):
            report.append("# Traceability and test results: tests.csv\n\n" + csv_table(docs / "tests.csv"))
    report.append(fix_links((docs / "05_ai_review.md").read_text("utf-8"), docs))
    to_pdf(report, sub / "01_Report.pdf", "TSIS 01 Report - Anel Yeraliyeva")

    evidence = [info.replace("Personal website", "AI evidence"),
                fix_links((docs / "05_ai_review.md").read_text("utf-8"), docs)]
    for f in sorted((ROOT / "ai").glob("exchange-*.md")):
        text = fix_links(f.read_text("utf-8"), ROOT / "ai")
        # show the YAML front matter as a code block instead of a horizontal rule
        front, rest = text.split("\n---\n", 1)
        evidence.append("```yaml\n" + front.lstrip("-\n") + "\n```\n\n" + rest)
    to_pdf(evidence, sub / "03_AI_Evidence.pdf", "TSIS 01 AI evidence - Anel Yeraliyeva")


if __name__ == "__main__":
    main()
