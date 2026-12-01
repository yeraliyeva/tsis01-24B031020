"""Build submission/05_presentation.pptx (10 slides) with python-pptx.

python-pptx is not a site dependency, so install it in a throw-away virtual environment:
    python3 -m venv /tmp/pptx-venv && /tmp/pptx-venv/bin/pip install python-pptx
    /tmp/pptx-venv/bin/python tools/build_presentation.py
"""
import pathlib

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "evidence"
PAPER, CARD, INK, MUTED, ACCENT = "FAF6EF", "FFFDF8", "2A211B", "6B5D52", "A84A2E"
SERIF, SANS = "Georgia", "Helvetica Neue"

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
W, H = prs.slide_width, prs.slide_height
CM = 360000


def rgb(hex_):
    return RGBColor.from_string(hex_)


def box(slide, x, y, w, h, fill=None, line=None):
    shape = slide.shapes.add_shape(1, x, y, w, h)  # 1 = rectangle
    shape.shadow.inherit = False
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(0.75)
    else:
        shape.line.fill.background()
    return shape


def text(slide, x, y, w, h, lines, size=18, font=SANS, color=INK, bold=False):
    frame = slide.shapes.add_textbox(x, y, w, h).text_frame
    frame.word_wrap = True
    for i, line in enumerate([lines] if isinstance(lines, str) else lines):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.space_after = Pt(size * 0.45)
        run = para.add_run()
        run.text = line
        run.font.size, run.font.name, run.font.bold = Pt(size), font, bold
        run.font.color.rgb = rgb(color)
    return frame


def slide(title, kicker=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    box(s, 0, 0, W, H, fill=PAPER)
    box(s, Emu(int(1.5 * CM)), Emu(int(1.2 * CM)), Emu(int(1.6 * CM)), Emu(int(0.12 * CM)), fill=ACCENT)
    if kicker:
        text(s, Emu(int(1.5 * CM)), Emu(int(1.5 * CM)), Emu(int(28 * CM)), Emu(int(1 * CM)), kicker.upper(), 11, SANS, ACCENT, True)
    text(s, Emu(int(1.5 * CM)), Emu(int(2.2 * CM)), Emu(int(30 * CM)), Emu(int(2 * CM)), title, 32, SERIF, INK, True)
    return s


def bullets(s, items, x=1.5, y=4.6, w=15.5, size=17):
    text(s, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(w * CM)), Emu(int(13 * CM)), ["•  " + i for i in items], size)


def picture(s, name, x, y, w=None, h=None):
    kwargs = {}
    if w:
        kwargs["width"] = Emu(int(w * CM))
    if h:
        kwargs["height"] = Emu(int(h * CM))
    pic = s.shapes.add_picture(str(EVIDENCE / name), Emu(int(x * CM)), Emu(int(y * CM)), **kwargs)
    pic.line.color.rgb = rgb("D9C9B6")
    return pic


def card(s, x, y, w, h, big, small):
    box(s, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(w * CM)), Emu(int(h * CM)), fill=CARD, line="D9C9B6")
    box(s, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(w * CM)), Emu(int(0.12 * CM)), fill=ACCENT)
    text(s, Emu(int((x + 0.6) * CM)), Emu(int((y + 0.6) * CM)), Emu(int((w - 1.2) * CM)), Emu(int(2 * CM)), big, 30, SERIF, ACCENT, True)
    text(s, Emu(int((x + 0.6) * CM)), Emu(int((y + 2.4) * CM)), Emu(int((w - 1.2) * CM)), Emu(int((h - 2.6) * CM)), small, 13, SANS, MUTED)


# 1 Title
s = prs.slides.add_slide(prs.slide_layouts[6])
box(s, 0, 0, W, H, fill=PAPER)
box(s, Emu(int(1.5 * CM)), Emu(int(6 * CM)), Emu(int(2.4 * CM)), Emu(int(0.15 * CM)), fill=ACCENT)
text(s, Emu(int(1.5 * CM)), Emu(int(6.6 * CM)), Emu(int(20 * CM)), Emu(int(3 * CM)), "A calm personal website in three languages", 38, SERIF, INK, True)
text(s, Emu(int(1.5 * CM)), Emu(int(10.4 * CM)), Emu(int(20 * CM)), Emu(int(3 * CM)),
     ["TSIS #01 · Software Engineering · KBTU", "Anel Yeraliyeva · 24B031020"], 18, SANS, MUTED)
picture(s, "local-home-ru-375-menu.png", 24.5, 1.5, h=16)

# 2 Approach
s = slide("Documents first, then vibe coding", "The task and my approach")
bullets(s, [
    "Goal: an original personal site in Kazakh, Russian and English, on InfinityFree over HTTPS",
    "Before any code: 11 FR, 8 NFR, 8 user stories with 9 Given/When/Then criteria",
    "Privacy table: what is public, private or omitted; no photos, phone, address or grades",
    "Design in PlantUML: sitemap, wireframes, sequence and component diagrams",
    "Only then: Claude Code (Sonnet 5.5) generated the first version from those files",
], w=29)

# 3 History
s = slide("Development history", "From first prompt to today")
steps = [("T1–T3", "Requirements, privacy, design"), ("Exchange 02", "First site from my docs"),
         ("Exchange 03", "Static + browser tests"), ("Exchange 04", "Fixed a crashing test tool"),
         ("Exchange 05", "Refactor, pixel-identical"), ("Exchange 06", "Review: 16 findings"),
         ("Live", "Deployed on InfinityFree, 2026-12-01")]
for i, (head, body) in enumerate(steps):
    x = 1.5 + i * 4.3
    box(s, Emu(int((x + 0.2) * CM)), Emu(int(5.2 * CM)), Emu(int(0.5 * CM)), Emu(int(0.5 * CM)), fill=ACCENT)
    text(s, Emu(int(x * CM)), Emu(int(6.2 * CM)), Emu(int(4.1 * CM)), Emu(int(1 * CM)), head, 15, SERIF, INK, True)
    text(s, Emu(int(x * CM)), Emu(int(7.3 * CM)), Emu(int(4.0 * CM)), Emu(int(3 * CM)), body, 13, SANS, MUTED)
box(s, Emu(int(1.7 * CM)), Emu(int(5.42 * CM)), Emu(int(26 * CM)), Emu(int(0.06 * CM)), fill="D9C9B6")
text(s, Emu(int(1.5 * CM)), Emu(int(11.5 * CM)), Emu(int(30 * CM)), Emu(int(3 * CM)),
     "Every step is a separate Git commit; every AI conversation is saved with the exact prompt and the complete answer in ai/.", 15, SANS, INK)

# 4 Features
s = slide("Key features", "What a visitor gets")
bullets(s, [
    "Five pages + translated 404: Home, About, Activities, Projects, Contact",
    "KK / RU / EN on every page; choice kept across pages (?lang= + localStorage)",
    "<html lang>, titles and descriptions change with the language",
    "Mobile menu at 375 px, no sideways scrolling",
    "Contact form: localized validation, opens a public GitHub issue (with a clear warning)",
    "No external requests, no trackers, strict CSP",
], w=14.5, size=16)
picture(s, "local-home-kk-desktop.png", 16.8, 4.4, w=15.4)

# 5 Design
s = slide("Architecture and key decisions", "Design")
s.shapes.add_picture(str(ROOT / "docs" / "diagrams" / "components.png"), Emu(int(1.5 * CM)), Emu(int(4.6 * CM)), width=Emu(int(17 * CM)))
text(s, Emu(int(19.5 * CM)), Emu(int(4.6 * CM)), Emu(int(12.5 * CM)), Emu(int(12 * CM)), [
    "D1 · Multi-page static HTML",
    "Real URLs and titles, works without JS. Cost: the header is repeated in six files, guarded by the checker.",
    "D2 · One dictionary for three languages",
    "One key per sentence, easy to test for gaps. Cost: search engines mostly see English.",
    "D4 · Public GitHub issue instead of email",
    "No secrets, no published email, nothing stored. Cost: needs a GitHub account and the message is public.",
], 14)

# 6 Mobile
s = slide("Mobile and three languages", "Responsive")
picture(s, "local-home-ru-375-menu.png", 1.5, 4.4, h=12.8)
picture(s, "local-contact-ru-375-error.png", 8.8, 4.4, h=12.8)
picture(s, "local-activities-kk-375.png", 16.1, 4.4, h=12.8)
text(s, Emu(int(23.6 * CM)), Emu(int(4.6 * CM)), Emu(int(8.5 * CM)), Emu(int(12 * CM)), [
    "Menu open (RU)", "Form errors in Russian", "Activities in Kazakh",
    "Checked automatically: 6 pages × 3 languages × 375 / 1280 px, no horizontal scroll.",
], 14, SANS, MUTED)

# 7 Testing
s = slide("Testing and quality", "Evidence")
card(s, 1.5, 4.6, 9.5, 5.5, "28", "tests in tests.csv; every AC-01…AC-09 traced to at least one test")
card(s, 11.8, 4.6, 9.5, 5.5, "174", "automated browser checks passing in headless Chromium (0 failed)")
card(s, 22.1, 4.6, 9.5, 5.5, "2 → PASS", "About and Activities failed while my facts were placeholders; re-run after typing them passes")
text(s, Emu(int(1.5 * CM)), Emu(int(11.2 * CM)), Emu(int(30 * CM)), Emu(int(5 * CM)), [
    "Static checker: markers, links, http://, alt text, identical translation keys, English fallback = dictionary",
    "Real defect found by my own test: the browser check read an HTML comment instead of the results",
    "Deployed site (tests/live_check.mjs): 94 passed, 1 failed: the GitHub repo for the form does not exist yet",
], 15)

# 8 AI workflow
s = slide("AI workflow and agentic review", "Task 7")
card(s, 1.5, 4.6, 7, 5.5, "6", "saved exchanges: planning, implementation, testing, debugging, refactoring, review")
card(s, 9.3, 4.6, 7, 5.5, "16", "findings from a read-only review agent")
card(s, 17.1, 4.6, 14.5, 5.5, "12 · 3 · 1", "accepted · corrected · rejected. Rejected: HSTS on a free host with a short-lived certificate")
text(s, Emu(int(1.5 * CM)), Emu(int(11.2 * CM)), Emu(int(30 * CM)), Emu(int(5 * CM)), [
    "Context engineering: requirement IDs, design, privacy rules, AGENTS.md, exact error output",
    "The agent never ran code; every claim was checked with tests, DOM dumps or screenshot comparison",
], 15)

# 9 Challenges
s = slide("Challenges and limitations", "Honest status")
bullets(s, [
    "Keeping three languages in sync: solved with one dictionary and a checker that fails on gaps",
    "Testing the contact form without opening tabs: window.open is replaced inside the test frame",
    "Headless screenshots lied about the mobile layout; measuring inside an iframe did not",
    "Not done yet: GitHub repository (form link 404s), manual test with a classmate, Firefox/Safari, teacher checkpoints",
    "Without JavaScript the site is English only; Firefox and Safari not tested yet",
], w=29)

# 10 Summary
s = slide("Summary and next steps", "Report in one slide")
bullets(s, [
    "Requirements → design → AI-generated code → tests → review → fixes, all traceable by ID and commit",
    "Next: create the repo, re-run the live check, test with a classmate in Firefox and Safari",
    "Later: generate /kk/, /ru/, /en/ pages from the dictionary, so every language has its own URL",
    "Website: https://yeraliyeva-anel-kbtu.wuaze.com",
    "Repository: github.com/yeraliyeva/tsis01-24B031020 (to be created) · release tag v1.0",
], w=29)

out = ROOT / "submission" / "05_presentation.pptx"
prs.save(out)
print("wrote", out.relative_to(ROOT), len(prs.slides), "slides")
