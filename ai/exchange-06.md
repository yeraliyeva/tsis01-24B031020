---
id: 6
date: 2026-11-30
tool: Claude Code CLI 2.1.332 (claude -p, non-interactive)
model: claude-sonnet-5-5 (Sonnet 5.5)
stage: review
---
## Prompt summary

A read-only agentic review before deployment. I gave the requirement IDs, design, privacy rules, conventions and the list of code files, told it the FACT tokens are intentional, and asked for numbered findings (severity, file and line, why, concrete fix) in four areas: requirements, security, accessibility, maintainability. It could only read files.

## Exact prompt

~~~~text
Please do a read-only code review of my TSIS #01 personal website before I deploy it. Do not edit any file, only report.

Context:
- Requirements with IDs: docs/requirements.csv (FR-01..FR-11, NFR-01..NFR-08, AC-01..AC-09) and docs/01_requirements.md
- Design and decisions: docs/03_design.md; privacy rules: docs/02_content_privacy.md; conventions: AGENTS.md
- Code: src/ (6 HTML pages, .htaccess, css/style.css, i18n/strings.js, js/i18n.js, js/site.js, js/contact.js). It is uploaded as-is to InfinityFree (Apache, free plan, HTTPS via their free certificate).
- Tests: tests/check_site.py and tests/browser_check.py both pass. [[FACT:...]] tokens are intentional placeholders for my personal facts, ignore them.

Review against four areas: (1) requirements coverage, (2) security (CSP, headers, HTTPS redirect, mailto building, anything that could inject HTML), (3) accessibility (WCAG 2.2 AA: landmarks, headings, focus, labels, contrast, motion, language attributes), (4) maintainability.

Give me a numbered list of findings F-01, F-02, ... Each with: severity (high/medium/low), file and line, what is wrong, why it matters, and a concrete suggested fix. Only real problems you can point to in the code, no generic advice; if you are not sure about something (for example how InfinityFree behaves), say so instead of guessing. End with what you checked and found fine.
~~~~

## Complete response

~~~~markdown
# Pre-deployment review: TSIS #01 site

I edited nothing. Findings come from reading the code and docs. I didn't run either test script (I relied on your report that both pass; `browser_check.py` also rewrites an evidence file), and I reproduced nothing in a browser.

**Files changed during the review:** `docs/06_deployment.md`, `docs/08_checkpoints.md`, `submission.json`, `submission/02_Source.txt` and `submission/04_Demo.txt` now have uncommitted changes. My commands didn't write them. `src/` shows no changes.

## Findings

### Requirements coverage

**F-01 · high · `docs/tests.csv:1`**
- **Wrong:** the file has only the header row, and `docs/04_testing.md` has only headings.
- **Why:** your acceptance criterion 2 requires a test with a result for each of AC-01 to AC-09. `docs/06_deployment.md` also points to a "Tests on the deployed site" section that doesn't exist yet.
- **Fix:** add at least one row per AC. The harness covers AC-01, 02, 03, 07 and 08, so AC-04, 05, 06 and 09 need manual tests. Add the hosted-site section.

**F-02 · medium · `src/js/i18n.js:19-22`, `:70`**
- **Wrong:** `?lang=` always beats the stored choice, including in history entries. Open Home in EN, go to Projects, switch to RU, then press Back. A reload of that entry applies `?lang=en` and overwrites the stored `ru`. A back/forward-cache restore keeps the old English page and links without running the script again.
- **Why:** FR-03 says the choice is kept when moving between pages. I traced this from the code only.
- **Fix:** on `pageshow` with `event.persisted`, apply the stored language. For a reload from history (navigation type `back_forward`), prefer storage over the URL. Add a test for this.

**F-03 · medium · `src/js/contact.js:28-35`, `src/contact.html:79`**
- **Wrong:** the message can be 1000 characters, and each Cyrillic or Kazakh letter becomes 6 characters when encoded. A full message makes a `mailto:` URL of more than 6000 characters.
- **Why:** some mail clients and OS handlers, notably on Windows, are limited to about 2000 characters and may truncate or do nothing. The page still says the mail app should open. The exact limit depends on the client, and the AC-08 test uses only a short message.
- **Fix:** limit the encoded URL length (about 1800) and show a translated "shorten your message or write directly" error. Test with long KK or RU text on your target devices.

**F-04 · low · `src/contact.html:86-88`, `src/i18n/strings.js:111`, `:235`, `:359`**
- **Wrong:** `data-i18n` inside `<noscript>` never has a visible effect. With JavaScript on, the content isn't shown; with it off, nothing translates it. The KK and RU strings are unused.
- **Why:** visitors without JavaScript get this notice only in English, a small gap against FR-02.
- **Fix:** put three paragraphs in the `<noscript>`, with `lang="kk"`, `lang="ru"` and `lang="en"`.

### Privacy and security

**F-05 · medium · `src/projects.html:66`, `docs/02_content_privacy.md:35` and `:42`, `submission.json:4`**
- **Wrong:** the privacy table says the student ID is omitted from the site, but the repository link contains `24B031020`. The table also calls the group name private "only in `submission.json`", but that file is in a public repository. It currently holds a placeholder.
- **Why:** the published site contradicts your own privacy decision, and a committed group name stays in public history.
- **Fix:** for the ID, remove that link, or record that you accept the exposure and correct the table. For the group, don't commit the real value if you want it private (fill it only in the copy you submit).

**F-06 · low · `src/.htaccess:12-16`**
- **Wrong:** there is no `Strict-Transport-Security` header.
- **Why:** the 301 redirect still lets a first or typed `http://` request travel unprotected (NFR-05).
- **Fix:** after HTTPS works, add `Header always set Strict-Transport-Security "max-age=86400"` and raise it later. Leave out `includeSubDomains` and `preload` on a shared domain. Whether InfinityFree passes the header through is unverified.

**F-07 · low · `src/.htaccess:5`, `:12`**
- **Wrong:** both `<IfModule>` blocks fail silently if a module is unavailable, and local tests never serve these headers (`tests/browser_check.py:35` uses Python's server).
- **Why:** the site could go live without the redirect or CSP, and the CSP has never been exercised against your pages.
- **Fix:** after upload, run `curl -I` on the `http://` and `https://` URLs and check the browser console on all six pages. Record it in `tests.csv`. Optionally send the same CSP from the test server.

**F-08 · low · `src/js/i18n.js:70`, `src/i18n/strings.js:119`, `:243`, `:367`**
- **Wrong:** the language is stored on every page load, even if the visitor never chose one.
- **Why:** the privacy text says the stored item is "your language choice", but it may be an automatic default or come from a shared `?lang=` link.
- **Fix:** call `store()` only on a button click (links still carry `?lang=`), or reword the statement in all three languages.

### Accessibility

**F-09 · low · `src/css/style.css:106-110`**
- **Wrong:** the active language is shown only by fill and border color.
- **Why:** forced-colors mode (Windows contrast themes) overrides these, so the visible active state NFR-02 requires can disappear.
- **Fix:** add a non-color cue to `[aria-pressed="true"]`, such as an underline or thicker bottom border.

**F-10 · low · `src/*.html`, language buttons (e.g. `src/index.html:36-37`)**
- **Wrong:** the `title` values "Қазақша" and "Русский" are in another language than the page, with no `lang` attribute. The accessible name is only "KK" or "RU".
- **Why:** screen readers may mispronounce the names (WCAG 3.1.2).
- **Fix:** add `lang="kk"`, `lang="ru"` and `lang="en"` to the matching buttons. This covers their titles too.

**F-11 · low · `src/js/contact.js:50-55`, `src/contact.html:70`, `:75`, `:80`**
- **Wrong:** after a failed submit, every keystroke rewrites the error in an `aria-live` region. A submit can also update three regions while focus moves.
- **Why:** screen readers may repeat or overlap messages. This varies by reader and I haven't tested it.
- **Fix:** write `textContent` only when the message changes, then check with VoiceOver.

**F-12 · low · `src/i18n/strings.js:8`, `:132`, `:262`**
- **Wrong:** the `<nav>` label includes the word "navigation" in all three languages.
- **Why:** screen readers add the landmark type, giving "Main navigation navigation".
- **Fix:** use "Main", "Основная" and "Негізгі", and update the HTML fallback.

### Maintainability

**F-13 · low · `src/js/contact.js:63-64`, `src/js/i18n.js:26`**
- **Wrong:** if `strings.js` fails to load or has a syntax error, `i18n.js` doesn't run, but `contact.js` still enables Send. Pressing it throws and shows nothing.
- **Why:** you're about to hand-edit `strings.js`, where one stray quote causes this.
- **Fix:** return early in `contact.js` if `!window.I18N`, leaving the button disabled. Run `check_site.py` after entering facts.

**F-14 · low · `src/i18n/strings.js:98`, `:101` (repeated for RU and EN), `src/contact.html:54`, `:59`**
- **Wrong:** the email and LinkedIn address are stored three times plus the HTML fallback. A LinkedIn value without `https://` silently produces no link (`i18n.js:42`), and without JavaScript there is no `href`.
- **Why:** the copies can drift, and the form's recipient would then depend on the selected language.
- **Fix:** put the real `href` in the HTML and drop the translated attribute. Make the checker require identical email values across languages.

**F-15 · low · `tests/check_site.py:211-238`**
- **Wrong:** nothing checks that the English text in the HTML matches `STRINGS.en`.
- **Why:** the fallback, which search engines and no-JavaScript visitors see, can go stale unnoticed. I saw no mismatch by eye.
- **Fix:** compare each `data-i18n` element's text, and each title and description, with the `en` value.

**F-16 · low · `docs/requirements.csv:19`, `docs/03_design.md:37`, `docs/02_content_privacy.md:22`, `LICENSES.md:7`**
- **Wrong:**
  - NFR-07 says "one shared script", but there are two shared scripts plus `contact.js`.
  - The design says `site.js` marks the current page, but the HTML does.
  - Both other files describe an inline SVG favicon, but it's `favicon.png`.
- **Why:** a checker comparing docs with code will find these.
- **Fix:** correct the four statements.

## Not sure: check on the live host
- **Browser check:** your docs say InfinityFree adds a JavaScript/cookie test on first visit. If so, visitors without JavaScript may never reach your fallback, and the course checker could be affected.
- **Custom 404:** confirm the host serves your `404.html` for a nested missing URL such as `/a/b`.
- **Redirect:** confirm there is no loop. It uses `%{HTTP_HOST}` (`.htaccess:9`), which you could replace with your fixed hostname.
- **Directory listing:** open `/js/`. If files are listed, try `Options -Indexes` and confirm it doesn't cause a 500 error.
- **Caching:** after a re-upload, check that an old `strings.js` isn't overwriting new HTML text.

## Checked and found fine
- **Requirements:** the code has navigation and current-page marking, three languages with title, description and `<html lang>`, the mobile menu, the required sections, no grades, the privacy block and a translated 404.
- **Injection:** I found no `innerHTML`, `eval`, inline handlers or inline styles. `?lang=` is allow-listed, translations use `textContent`, and translated `href` values must start with `https://`.
- **Mailto:** subject and body are encoded, so user input can't add recipients or headers.
- **CSP:** it is compatible with the markup as written. External links are HTTPS with `rel="noopener noreferrer"`, and my search for password, secret, API key and FTP assignments in the current files found nothing (I didn't search git history).
- **Structure:** landmarks, one `h1` per page, sensible heading order, a skip link (including on 404), labelled fields, `autocomplete`, `aria-expanded`/`aria-controls`, Escape returning focus, and a hidden decorative SVG.
- **Contrast** (estimated by hand): main text, muted, accent, error and button text exceed 4.5:1, and field borders exceed 3:1.
- **Motion:** the reveal animation is off for reduced motion and for print.
- **Size:** all of `src/` is about 68 KB, within the 200 KB limit.
- **Not checked:** 320 px and 400% zoom, Firefox, Safari, screen readers and the hosted site.
~~~~

## Output used

All 16 findings were checked against the code. 12 accepted, 3 corrected, 1 rejected; the full table with reasons and commits is in `docs/05_ai_review.md`. The "not sure" list became my deployed-site tests D-T1 to D-T8.

## Problems found

- F-06 (HSTS) would be risky on InfinityFree's short-lived free certificate, whose renewal goes through their panel: a late renewal plus HSTS makes the site unreachable. Rejected for now.
- F-02 suggested preferring storage over `?lang=` on history reloads, which would break shared links and my AC-02 logic. I took only the back/forward-cache part.
- F-05 and F-14 pointed at real issues but proposed fixes that conflict with course rules (repository name, `submission.json`) or with how `contact.js` reads the address, so I corrected them differently.
- It noticed my uncommitted docs (deployment plan, submission files) while it was reading and said clearly that it had not written them. That was true: I was writing them at the same time.
- Several findings (F-11 screen reader behaviour, header handling on the host) are marked by the agent as untested. I kept that honesty in my table.

## Changes made

Three fix commits, grouped by area: c6e11da (scripts: F-02, F-03, F-08, F-11, F-13), 846aeb0 (accessibility: F-04, F-09, F-10, F-12), 84c2910 (checker and docs: F-14, F-15, F-16, F-05). Then 457e14b filled `tests.csv` and `04_testing.md` (F-01, F-07). New tests: T-18 (long message) and T-20 (fallback check mutation).

## Verification sources

- After each fix commit: `tests/check_site.py` 0 failed, `tests/browser_check.py` 172 passed, 0 failed.
- WCAG 2.2 success criteria 3.1.2 (Language of Parts), 1.4.1 (Use of Color), 4.1.3 (Status Messages).
- MDN: `pageshow` and `PageTransitionEvent.persisted`; MDN: `Strict-Transport-Security`.
- InfinityFree knowledge base on free SSL certificates.
