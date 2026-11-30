#!/usr/bin/env python3
"""Static checks for the site in src/. Standard library only, no network.

Run:  python3 tests/check_site.py
Prints one PASS / FAIL / WARN line per check and exits with 1 if anything fails.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SRC = Path(__file__).resolve().parent.parent / "src"
LANGS = ["kk", "ru", "en"]
SECTIONS = ["intro", "education", "subjects", "activities",
            "projects", "plans", "contact", "privacy"]
NAV_PAGES = ["index.html", "about.html", "activities.html",
             "projects.html", "contact.html"]
TEST_IDS = ["lang-kk", "lang-ru", "lang-en", "menu"]
FACT = re.compile(r"\[\[FACT:[^\]]*\]\]")


class Page(HTMLParser):
    """Reads one HTML file and keeps every start tag and the <title> text."""

    def __init__(self, path):
        super().__init__()
        self.name = path.name
        self.tags = []          # list of (tag, attributes, is_inside_nav)
        self.title = ""
        self._in_title = False
        self._in_nav = False
        self._svg_depth = 0     # an <svg> may have its own <title>
        self.fallback = []      # (key, English text written in the HTML) for data-i18n elements
        self._open = []         # data-i18n elements whose text is being collected
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = {key: value or "" for key, value in attrs}
        self.tags.append((tag, attributes, self._in_nav))
        if "data-i18n" in attributes:
            self._open.append((tag, attributes["data-i18n"], []))
        if tag == "svg":
            self._svg_depth += 1
        elif tag == "nav":
            self._in_nav = True
        elif tag == "title" and not self._svg_depth:
            self._in_title = True

    def handle_endtag(self, tag):
        if self._open and self._open[-1][0] == tag:
            _, key, parts = self._open.pop()
            self.fallback.append((key, " ".join("".join(parts).split())))
        if tag == "svg":
            self._svg_depth -= 1
        elif tag == "nav":
            self._in_nav = False
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        for _, _, parts in self._open:
            parts.append(data)
        if self._in_title:
            self.title += data

    def find(self, wanted):
        """Attributes of every tag with this name."""
        return [attrs for tag, attrs, _ in self.tags if tag == wanted]


failures = 0


def report(name, problems):
    """Print the result of one check. An empty problem list means it passed."""
    global failures
    if problems:
        failures += 1
        print("FAIL  " + name + ": " + "; ".join(problems))
    else:
        print("PASS  " + name)


def check_every_page(pages, name, test):
    """Run test(page) on all pages. The test returns True when the page is fine."""
    report(name, [page.name for page in pages if not test(page)])


def has_meta(page, name):
    return any(meta.get("name") == name and meta.get("content", "").strip()
               for meta in page.find("meta"))


def check_head(pages):
    check_every_page(pages, '<meta charset="utf-8">', lambda p: any(
        m.get("charset", "").lower() == "utf-8" for m in p.find("meta")))
    check_every_page(pages, "viewport meta", lambda p: has_meta(p, "viewport"))
    check_every_page(pages, "non-empty <title>", lambda p: p.title.strip() != "")
    check_every_page(pages, "meta description", lambda p: has_meta(p, "description"))
    check_every_page(pages, "<html lang>", lambda p: any(
        h.get("lang", "").strip() for h in p.find("html")))


def check_structure(pages):
    for test_id in TEST_IDS:
        check_every_page(pages, 'button data-testid="%s"' % test_id, lambda p: any(
            b.get("data-testid") == test_id for b in p.find("button")))

    def nav_is_complete(page):
        links = [attrs.get("href") for tag, attrs, in_nav in page.tags
                 if tag == "a" and in_nav]
        return links == NAV_PAGES

    check_every_page(pages, "navigation has the 5 page links", nav_is_complete)
    check_every_page(pages, "exactly one <h1>", lambda p: len(p.find("h1")) == 1)

    found = {attrs.get("data-section") for p in pages for _, attrs, _ in p.tags}
    report("all 8 data-section names exist",
           ["missing " + name for name in SECTIONS if name not in found])


def check_images(pages):
    report("every <img> has alt", [
        "%s (%s)" % (p.name, img.get("src", "?"))
        for p in pages for img in p.find("img") if "alt" not in img])

    def svg_is_described(svg):
        return (svg.get("aria-hidden") == "true"
                or svg.get("aria-label", "").strip() != ""
                or svg.get("role") == "img")

    report("every <svg> is hidden or labelled", [
        p.name for p in pages for svg in p.find("svg") if not svg_is_described(svg)])


def check_links(pages):
    problems = []
    for page in pages:
        for _, attrs, _ in page.tags:
            for attribute in ("href", "src"):
                if attribute not in attrs:
                    continue
                url = urlsplit(attrs[attribute])
                # Skip https:, mailto: and similar links, and pure "#anchor" links.
                if url.scheme or url.netloc or not url.path:
                    continue
                # All pages sit directly in src/, so "x" and "/x" both mean src/x.
                target = SRC / unquote(url.path).lstrip("/")
                if target.is_dir():
                    target = target / "index.html"
                if not target.is_file():
                    problems.append("%s -> %s" % (page.name, attrs[attribute]))
    report("relative href/src point to files in src/", problems)


def read_sources():
    """Text of every file in src/, as {relative path: text}."""
    return {str(path.relative_to(SRC)): path.read_text(encoding="utf-8", errors="replace")
            for path in sorted(SRC.rglob("*"))
            if path.is_file() and path.name != ".DS_Store"}


def check_no_http(sources):
    report("no http:// in src/", [
        "%s line %d" % (name, number)
        for name, text in sources.items()
        for number, line in enumerate(text.splitlines(), 1)
        if "http://" in line.lower()])


def parse_strings(text):
    """Turn strings.js into a dict. Returns (strings, list of duplicated keys).

    The object is JSON except for the comments on their own lines and the
    unquoted language names, so we fix those two things and use the json module.
    """
    text = re.sub(r"(?m)^\s*//.*$", "", text)
    text = re.sub(r"(?m)^(\s*)(%s)\s*:" % "|".join(LANGS), r'\1"\2":', text)
    start = text.index("{", text.index("window.STRINGS"))
    duplicates = []

    def collect(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                duplicates.append(key)
            result[key] = value
        return result

    # raw_decode stops after the object, so the closing ";" does not matter.
    strings, _ = json.JSONDecoder(object_pairs_hook=collect).raw_decode(text, start)
    return strings, duplicates


def used_keys(pages):
    """Every translation key the HTML asks for, as {key: page}, plus bad syntax."""
    keys, bad = {}, []
    for page in pages:
        for tag, attrs, _ in page.tags:
            if "data-i18n" in attrs:
                keys[attrs["data-i18n"]] = page.name
            for pair in attrs.get("data-i18n-attr", "").split(";"):
                if not pair.strip():
                    continue
                parts = [part.strip() for part in pair.split(":")]
                if len(parts) == 2 and all(parts):
                    keys[parts[1]] = page.name
                else:
                    bad.append('%s "%s"' % (page.name, pair))
            # js/i18n.js builds the title and description keys from data-page.
            if tag == "body":
                for suffix in ("title", "description"):
                    keys["page.%s.%s" % (attrs.get("data-page"), suffix)] = page.name
    return keys, bad


def check_translations(pages, sources):
    try:
        strings, duplicates = parse_strings(sources["i18n/strings.js"])
    except (KeyError, ValueError) as error:
        report("strings.js can be read", [str(error)])
        return
    report("strings.js can be read", [])

    report("strings.js has exactly kk, ru, en",
           [] if sorted(strings) == sorted(LANGS) else ["found " + ", ".join(strings)])
    report("no key is written twice", duplicates)

    tables = {lang: strings.get(lang, {}) for lang in LANGS}
    all_keys = set().union(*tables.values())
    report("the three languages have the same keys", [
        "%s lacks %s" % (lang, key)
        for lang in LANGS for key in sorted(all_keys - set(tables[lang]))])
    report("no empty translation", [
        "%s %s" % (lang, key)
        for lang in LANGS for key, value in tables[lang].items()
        if not isinstance(value, str) or not value.strip()])

    keys, bad = used_keys(pages)
    report("data-i18n-attr is written as attr:key", bad)
    report("every key used in the HTML exists in kk, ru and en", [
        "%s (%s) missing in %s" % (key, page, lang)
        for key, page in sorted(keys.items())
        for lang in LANGS if key not in tables[lang]])


def check_fallback_and_contacts(pages, sources):
    """Review F-15 and F-14: the English text in the HTML equals STRINGS.en, and contact
    details are the same in every language (a typo in one language would change the recipient)."""
    try:
        strings, _ = parse_strings(sources["i18n/strings.js"])
    except (KeyError, ValueError):
        return  # already reported by check_translations
    english = strings.get("en", {})
    clean = lambda text: " ".join((text or "").split())
    stale = []
    for page in pages:
        for key, text in page.fallback:
            if key in english and text != clean(english[key]):
                stale.append('%s %s: HTML "%s" vs en "%s"' % (page.name, key, text, english[key]))
        body = page.find("body")
        name = body[0].get("data-page") if body else None
        if clean(page.title) != clean(english.get("page.%s.title" % name)):
            stale.append("%s <title> differs from page.%s.title" % (page.name, name))
        description = [m.get("content") for m in page.find("meta") if m.get("name") == "description"]
        if description and clean(description[0]) != clean(english.get("page.%s.description" % name)):
            stale.append("%s meta description differs from page.%s.description" % (page.name, name))
    report("English text in the HTML matches STRINGS.en", stale)
    report("contact details are identical in kk, ru and en", [
        key for key in ("contact.email", "contact.linkedin")
        if len({strings.get(lang, {}).get(key) for lang in LANGS}) != 1])


def warn_about_facts(sources):
    """Placeholders are expected while the facts are being typed, so only warn."""
    tokens = {}
    for name, text in sources.items():
        for token in FACT.findall(text):
            tokens.setdefault(token, set()).add(name)
    for token, files in sorted(tokens.items()):
        print("WARN  %s still in %s" % (token, ", ".join(sorted(files))))
    if tokens:
        print("WARN  %d different FACT tokens to fill in before release" % len(tokens))
    else:
        print("PASS  no [[FACT:...]] tokens left")


def main():
    pages = [Page(path) for path in sorted(SRC.glob("*.html"))]
    if not pages:
        print("FAIL  no HTML files found in " + str(SRC))
        return 1
    sources = read_sources()

    check_head(pages)
    check_structure(pages)
    check_images(pages)
    check_links(pages)
    check_no_http(sources)
    check_translations(pages, sources)
    check_fallback_and_contacts(pages, sources)
    warn_about_facts(sources)

    print("\n%d pages checked, %d failed check(s)" % (len(pages), failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
