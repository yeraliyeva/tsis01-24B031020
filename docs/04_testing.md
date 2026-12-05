# Testing, security and quality

All results below were produced on 2026-11-30 and 2026-12-01 on my laptop against the local copy of `src/` served by `python3 -m http.server`. The full table with steps, expected and actual results is [tests.csv](tests.csv) (44 tests, every AC-01 to AC-09 covered at least once). The deployed site was tested on 2026-12-01 and again on 2026-12-02 (end of this file). The test with another person was done on 2026-12-05.

## Automated checks

| Script | What it checks | Latest result | Evidence |
| --- | --- | --- | --- |
| `tests/check_site.py` | charset, viewport, title, description, `<html lang>`, language and menu test IDs, 5 nav links, one `h1`, all 8 `data-section` names, alt / hidden SVG, relative links exist, no `http://`, translation keys identical in kk/ru/en and none empty, English fallback equals `STRINGS.en`, `[[FACT:...]]` placeholders (warning) | 0 failed, no FACT tokens left (2026-12-01) | [check-site.txt](evidence/check-site.txt) |
| `tests/browser_check.py` + `tests/harness.html` | Real headless Chromium. AC-01 Kazakh switch, AC-02 language kept across pages and URL vs storage, AC-03 menu at 375 px on all pages, no horizontal scroll in 3 languages at 375 and 1280 px (also with the menu open), no empty translated text, AC-07 errors in Russian with no GitHub tab, AC-08 exact GitHub issue link (title, body, new tab, `noopener`) and the public-message warning, long-message guard | 174 passed, 0 failed, 0 warnings (2026-12-01) | [browser-check.txt](evidence/browser-check.txt) |

The browser check runs only headless, with a throw-away profile, and blocks all network access except `127.0.0.1`. `window.open` is replaced inside the test frame and records the URL instead of opening a tab, so the site code needed no test hook. (Until 2026-12-01 the form used `mailto:`, caught through Chrome's Navigation API.)

### Traceability (AC → test)

| AC | Test(s) | Result |
| --- | --- | --- |
| AC-01 | T-01 | PASS |
| AC-02 | T-02, T-03 | PASS |
| AC-03 | T-04, T-05 | PASS |
| AC-04 | T-06 (FAIL, placeholders), T-23 re-run | PASS |
| AC-05 | T-07 (FAIL, placeholders), T-24 re-run | PASS |
| AC-06 | T-08 | PASS |
| AC-07 | T-09, T-10, re-run T-26 | PASS |
| AC-08 | T-11 (old mailto form), T-25 (GitHub issue) | PASS |
| AC-09 | T-12 (old text), T-27 | PASS |

Extra tests without an AC: translations (T-13, T-14), links (T-15), page metadata and accessibility markers (T-16), 404 handling (T-17), long-message guard from the AI review (T-18, T-28), test-tool defect (T-19), the new fallback check proven by a deliberate mutation (T-20), refactor regression by screenshot comparison (T-21), browser compatibility (T-22).

## Manual user testing

**Done on 2026-12-05.** One other person (a classmate) used the deployed site on their own phone without my help, with these tasks:

1. Switch the site to the language you read best and find where I studied before KBTU.
2. Find one project and tell me what my role was.
3. Open the menu on your phone and go to Activities.
4. Try to send me a message with the message field left empty, then a correct one, and tell me what you expect to happen with it.
5. Find out what the site stores about you.

| Date | Tester (first name or role) | Device / browser | Task | What happened | Defect? | Fix |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-05 | a classmate from my group | own phone, hosted site (model and browser not written down) | tasks 1–5 | finished all tasks without help; languages, menu, Activities and the form messages worked; no problems reported | no | — |

## Defects and corrections

| # | Found by | Defect | Correction | Evidence |
| --- | --- | --- | --- | --- |
| D-01 | First run of my browser check (T-19) | `browser_check.py` crashed with `JSONDecodeError`: its regex matched `<pre id="results">` inside an HTML comment of the harness | Regex now has to start at `[` (AI exchange 04) | commit 492b7ae, [browser-check-first-run.txt](evidence/browser-check-first-run.txt) |
| D-02 | Me, first look at the generated site | Kazakh meta descriptions attached `-ның` to the Latin name; home cards wrapped 3 + 1; no favicon, so every page caused a 404 for `/favicon.ico` | Rewrote the five descriptions, added `favicon.png`, adjusted the topic grid | commit "Polish after the first look" |
| D-03 | AI review F-02 | After Back, a page from the back/forward cache showed the old language | `pageshow` re-applies the saved language | commit c6e11da |
| D-04 | AI review F-03 | A long Cyrillic or Kazakh message produced a `mailto:` link above 6000 characters, which some mail apps ignore | Links over 1800 characters are refused with a translated error (since 2026-12-01: GitHub issue links over 4000) | commit c6e11da, T-18, T-28 |
| D-05 | AI review F-13 | If `strings.js` failed to load, Send was enabled but crashed | `contact.js` stops early and Send stays disabled | commit c6e11da |
| D-06 | AI review F-04, F-09, F-10, F-12 | No-JS notice only in English, active language shown by colour only, language button names without `lang`, "Main navigation navigation" in screen readers | Fixed as listed in [05_ai_review.md](05_ai_review.md) | commit 846aeb0 |
| D-07 | T-06, T-07 | About and Activities still showed `[[FACT:...]]` placeholders | Facts typed in kk/ru/en on 2026-12-01; T-23 and T-24 PASS | commit 37978ee |
| D-09 | Live check T-41 | The contact form links to a GitHub repository that does not exist yet (404) | Closed 2026-12-02: repository created with Issues enabled; re-run T-44 PASS | [live-check-first-run.txt](evidence/live-check-first-run.txt), [live-check.txt](evidence/live-check.txt) |
| D-08 | Me, privacy review | The `mailto:` form needed a published email address | Contact now goes through GitHub only; the form opens a public issue and warns about it | commit 37978ee, T-25, T-27 |

## HTTPS, input validation, secrets, authentication, failure handling, backup

- **HTTPS:** InfinityFree's free SSL certificate plus a 301 redirect in `.htaccess` (with a guard against redirect loops behind a proxy). The site loads nothing from other hosts, so there is no mixed content; `check_site.py` fails on any `http://`. HSTS was considered and rejected for now (see 05_ai_review.md, R-06).
- **Headers:** `.htaccess` sets `Content-Security-Policy` (only `'self'`, no inline scripts or styles), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `frame-ancestors 'self'`. InfinityFree applies them: verified on the live site (D-T3, T-34).
- **Input validation:** the only input is the contact form. Required fields, length limits (`maxlength`, encoded-link limit of 4000 characters) and localized messages through the Constraint Validation API. User input is never written into the page as HTML; it only goes into `encodeURIComponent` for the GitHub issue link, so it cannot change the target or add parameters. The link opens with `noopener`. `?lang=` is checked against an allow-list.
- **Secrets:** there are none. No API keys, no form service, no passwords. InfinityFree and GitHub credentials are never written into the repository. Before tagging I search the history: `git log -p | grep -iE "password|token|secret|ftp"`.
- **Authentication:** none (`has_auth: false`), so no private content exists on the site.
- **Hosting:** see the limitations in [06_deployment.md](06_deployment.md): anti-bot cookie, FTP 451 workaround for `strings.js`, the host-managed certificate.
- **Graceful failure:** without JavaScript every page still shows English text, all links work and the menu stays expanded; the no-JS notice is in three languages. Blocked `localStorage` is caught; the language then travels only in the URL. Unknown URLs show the translated `404.html`.
- **Backup:** the Git repository on GitHub is the source of truth; `src/` can be re-uploaded at any time. Release `v1.0` will be tagged.

## Tests on the deployed site

Run first on 2026-12-01 and again on 2026-12-02 against https://yeraliyeva-anel-kbtu.wuaze.com with `node tests/live_check.mjs`. `browser_check.py` cannot run there, because its harness has to be on the same origin as the pages; `live_check.mjs` drives the same headless Chromium through the DevTools protocol instead and repeats the important checks on the real host. Result: 94 passed, 1 failed on the first run ([live-check-first-run.txt](evidence/live-check-first-run.txt)); after the GitHub repository was created, **95 passed, 0 failed** ([live-check.txt](evidence/live-check.txt)). Screenshots `docs/evidence/deployed-*.png`, rows T-29 to T-44 in tests.csv.

| ID | Check | Result |
| --- | --- | --- |
| D-T1 | `http://` → server answers 301 to `https://`; certificate valid (TLS 1.3, ZeroSSL, covers the host); anti-bot cookie `__test` and `?i=1` reload on the first visit, as mentioned in the privacy statement | PASS (T-29, T-30, T-31) |
| D-T2 | All pages and assets load, no `http://`, no other hosts | PASS (T-32, T-33) |
| D-T3 | CSP, `nosniff`, `Referrer-Policy` sent; no console errors or CSP violations | PASS (T-34, T-35) |
| D-T4 | 6 pages × KK/RU/EN: `<html lang>`, translated titles, no empty text or placeholders, Kazakh letters; language kept when following a link | PASS (T-36, T-37) |
| D-T5 | 375 px: menu works and no sideways scrolling on 5 pages × 3 languages; 1280 px no overflow | PASS (T-38, T-36) |
| D-T6 | Contact form: Russian errors; valid input builds the right GitHub issue link | PASS (T-39, T-40) |
| D-T6 | The GitHub repository behind that link exists with Issues enabled | FAIL on 2026-12-01 (T-41, not created yet), PASS on 2026-12-02 (T-44) |
| D-T7 | Unknown URL, also nested `/a/b/c`: status 404, translated and styled page | PASS (T-42) |
| D-T8 | `/js/`, `/css/`, `/i18n/` do not list files (403) | PASS (T-43) |
| D-T9 | Firefox and Safari | Not automated (no Firefox or Safari automation on this machine); the only other-browser check is the classmate's phone on 2026-12-05, browser not written down |

Kazakh letters checked by eye on the live screenshots `deployed-activities-kk-375.png` and `deployed-404-kk-desktop.png`: ә, ғ, қ, ң, ұ, ү, і render correctly with the system fonts (ө and һ do not appear in those two screenshots).
