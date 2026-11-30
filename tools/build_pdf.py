"""Build submission/01_Report.pdf and submission/03_AI_Evidence.pdf from the Markdown/CSV sources.

The PDFs are generated, never edited by hand, so they always say the same as docs/ and ai/.
Needs Node (npx, for the `marked` Markdown converter) and Google Chrome (headless print).
Usage: python3 tools/build_pdf.py            (set CHROME=/path/to/chrome if not on macOS)
"""
import csv
import os
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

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


def fix_links(md, base):
    # images are resolved from the temp HTML, so make docs-relative paths absolute file URLs
    return md.replace("](diagrams/", f"]({(base / 'diagrams').as_uri()}/").replace(
        "](evidence/", f"]({(base / 'evidence').as_uri()}/")


def to_pdf(parts, out, title):
    md = "\n\n".join(f'<div class="part"></div>\n\n{p}' if i else p for i, p in enumerate(parts))
    html = subprocess.run(["npx", "-y", "marked@15.0.12", "--gfm"], input=md, capture_output=True,
                          text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "report.html"
        page.write_text(f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
                        f"<style>{CSS}</style></head><body>{html}</body></html>", encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
                        f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True)
    print("wrote", out.relative_to(ROOT))


def main():
    docs, sub = ROOT / "docs", ROOT / "submission"
    info = (
        '<div class="cover">\n\n# TSIS #01: Personal website\n\n'
        "Anel Yeraliyeva · 24B031020 · Software Engineering, KBTU\n\n"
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
    evidence += [f.read_text("utf-8").replace("\n---\n", "\n\n", 1).replace("---\n", "```yaml\n", 1).replace(
        "\n\n## Prompt summary", "\n```\n\n## Prompt summary", 1) for f in sorted((ROOT / "ai").glob("exchange-*.md"))]
    to_pdf(evidence, sub / "03_AI_Evidence.pdf", "TSIS 01 AI evidence - Anel Yeraliyeva")


if __name__ == "__main__":
    main()
