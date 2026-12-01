# AI workflow and agentic review

## How I used AI

I used one tool for the whole project: Claude Code CLI 2.1.332 with the model Sonnet 5.5 (`claude-sonnet-5-5`), run non-interactively (`claude -p`) inside this repository. Every exchange is saved with the exact prompt and the complete response in [ai/](../ai/):

| # | Stage | What I asked for | File |
| --- | --- | --- | --- |
| 01 | planning | Requirements baseline, risks, stories, backlog | [exchange-01.md](../ai/exchange-01.md) |
| 02 | implementation | First version of the whole site from my docs | [exchange-02.md](../ai/exchange-02.md) |
| 03 | testing | Static checker and headless-browser harness | [exchange-03.md](../ai/exchange-03.md) |
| 04 | debugging | Root cause of the `JSONDecodeError` in the browser check | [exchange-04.md](../ai/exchange-04.md) |
| 05 | refactoring | Remove dead CSS/JS without visual change | [exchange-05.md](../ai/exchange-05.md) |
| 06 | review | Read-only review against requirements, security, accessibility, maintainability | [exchange-06.md](../ai/exchange-06.md) |

The agent could read and write files only when I allowed it (exchanges 02, 03, 04, 05); it could never run shell commands, so every claim it made about working code was checked by me with the test scripts.

## Context given to the agent

I never sent a bare "make me a website". Each prompt named the files to read first and the rules that cannot be broken:

- **Requirements:** `docs/requirements.csv` with stable IDs (FR, NFR, US, AC) and `docs/01_requirements.md`.
- **Design and decisions:** `docs/03_design.md` (architecture, file layout, language algorithm, D1–D4).
- **Privacy rules:** `docs/02_content_privacy.md`; plus the `[[FACT:KEY]]` convention so the agent could not invent facts about me.
- **Repository map and conventions:** `AGENTS.md` (what is in `src/`, commands, naming, glossary, acceptance criteria) and which folders it must not touch.
- **Course constraints:** the checker markers (`data-testid`, `data-section`, `<html lang>`), HTTPS only, no external requests, InfinityFree without PHP mail.
- **Evidence:** test output or the exact traceback when something failed (exchange 04).

## Review findings

The review (exchange 06) was read-only: the agent had `Read`, `Glob` and `Grep` only. It returned 16 findings (F-01 to F-16) plus five "not sure, check on the live host" items. I checked each one against the code before deciding. Commits are short SHAs in this repository.

| ID | Suggestion | Decision | Reason | Evidence (commit, file, test) |
| --- | --- | --- | --- | --- |
| R-01 | F-01: `tests.csv` and `04_testing.md` were empty; add a test per AC and a hosted-site section | accepted | True at the time of the review; the AC table is an acceptance criterion in `AGENTS.md` | commit 457e14b, `docs/tests.csv` (22 tests), `docs/04_testing.md` |
| R-02 | F-02: back/forward cache shows the old language; also prefer storage over `?lang=` when a page is reloaded from history | corrected | The bfcache part is real (scripts do not run on restore), so I added a `pageshow` handler. I did not change the priority: `?lang=` must always win, otherwise a shared link could open in a different language than the sender saw, and AC-02 relies on it | commit c6e11da, `src/js/i18n.js`, T-03 still PASS |
| R-03 | F-03: long Cyrillic/Kazakh messages create `mailto:` links over 6000 characters | accepted | I calculated it: each letter becomes 6 characters, 1000 × 6 > 2000. Links over 1800 characters now show a translated error. (On 2026-12-01 the form switched to GitHub issues; the same guard now limits the issue URL to 4000 characters.) | commit c6e11da, `src/js/contact.js`, T-18, T-28 |
| R-04 | F-04: `data-i18n` inside `<noscript>` never translates | accepted | Correct, the script never sees `noscript` content when JS is on. Three paragraphs with `lang` attributes instead | commit 846aeb0, `src/contact.html` |
| R-05 | F-05: student ID is visible through the repository link; group "private" while `submission.json` is public | corrected | Both facts are true, but the course requires the repository name and `submission.json`. I kept them and corrected my privacy table so it tells the truth | commit 84c2910, `docs/02_content_privacy.md` |
| R-06 | F-06: add a `Strict-Transport-Security` header | rejected | InfinityFree's free certificate is short-lived (about 90 days) and its renewal goes through their control panel, which I do not control. If a renewal is late, HSTS would make the site unreachable instead of just showing a warning, and the subdomain sits on a shared free domain. The 301 redirect already covers normal visits. I will reconsider after HTTPS has been stable for a while | `src/.htaccess` unchanged; note in `docs/04_testing.md` |
| R-07 | F-07: headers and redirect are never exercised locally | accepted | Python's test server ignores `.htaccess`. Added hosted-site checks with `curl -I` and the console. On the live host `curl` is blocked by the anti-bot check, so `tests/live_check.mjs` reads the headers in headless Chromium instead (T-34 PASS) | `docs/04_testing.md` D-T1 to D-T3 |
| R-08 | F-08: language is stored on every load, not only when chosen | accepted | The privacy text says "your choice", so storing an automatic default contradicted it. Now only a button click is saved | commit c6e11da, `src/js/i18n.js`, T-03 |
| R-09 | F-09: active language shown by colour only | accepted | Underline added for forced-colors mode | commit 846aeb0, `src/css/style.css` |
| R-10 | F-10: language button names without `lang` | accepted | WCAG 3.1.2; `lang="kk|ru|en"` on the buttons | commit 846aeb0, all six HTML files |
| R-11 | F-11: live regions rewritten on every keystroke | accepted | Cheap fix: write only when the text changes. Not yet tried with VoiceOver | commit c6e11da, `src/js/contact.js` |
| R-12 | F-12: "Main navigation" + landmark role = "navigation navigation" | accepted | Label is now "Main" / "Основная" / "Негізгі" | commit 846aeb0, `src/i18n/strings.js` |
| R-13 | F-13: Send works but crashes if `strings.js` fails | accepted | I am about to edit `strings.js` by hand, so this can really happen | commit c6e11da, `src/js/contact.js` |
| R-14 | F-14: email and LinkedIn stored three times; move the address into the HTML | corrected | `contact.js` needs the address from the dictionary, so I kept it there, but the checker now fails if the three languages differ. Superseded on 2026-12-01: the site no longer shows an email or LinkedIn at all, so the address and that check were removed | commit 84c2910, then 37978ee |
| R-15 | F-15: nothing checks the English fallback text in the HTML | accepted | Added the check and proved it by changing one sentence on purpose (it failed, then passed after revert) | commit 84c2910, T-20 |
| R-16 | F-16: docs disagree with code (NFR-07 wording, `site.js` current page, SVG favicon) | accepted | All four statements were wrong; corrected | commit 84c2910, `docs/requirements.csv`, `docs/03_design.md`, `docs/02_content_privacy.md`, `LICENSES.md` |

Summary: 12 accepted, 3 corrected, 1 rejected.

The "not sure" items (InfinityFree browser check, nested 404, redirect loop, directory listing, caching after re-upload) are not decisions yet; they became deployed-site tests D-T1 to D-T8.

## Suggestions from the other exchanges

The review is not the only place where I disagreed with the agent:

- Exchange 01: I dropped its risk "the checker may want everything on one URL", because the Submission Guide explicitly allows several pages, and replaced its invented Lighthouse targets with a size limit I can measure.
- Exchange 04: I accepted the one-line regex fix but checked the explanation myself in the dumped DOM before trusting it.
- Exchange 05: I verified "no visual change" with byte-for-byte screenshot comparison instead of taking the claim on trust.
