---
id: 3
date: 2026-11-30
tool: Claude Code CLI 2.1.332 (claude -p, non-interactive)
model: claude-sonnet-5-5 (Sonnet 5.5)
stage: testing
---
## Prompt summary

Asked for two standard-library test scripts: a static checker for markers, links, `http://`, alt texts and translation keys, and a real-browser check driven by headless Chrome through a same-origin iframe harness. I listed the acceptance criteria each check must prove (AC-01, 02, 03, 07, 08) and said `src/` should not change unless it was needed for testability.

## Exact prompt

~~~~text
Now I need automated tests for my site (TSIS #01, task T6). Please read AGENTS.md, docs/requirements.csv (AC-01..AC-09, NFR-01..NFR-08) and the files in src/ first.

Please write two scripts, Python 3.9 standard library only (no pip, no Selenium/Playwright packages, the uni laptop setup is very basic):

1. tests/check_site.py — static checks over every src/*.html:
   - <meta charset="utf-8">, viewport meta, non-empty <title>, meta description, <html lang>
   - language buttons data-testid lang-kk / lang-ru / lang-en and the menu button data-testid="menu" on every page except it is fine to skip nothing (404 too)
   - the eight data-section names exist somewhere across the pages, and each page has exactly one <h1>
   - every <img> has alt, every <svg> has aria-hidden="true" or an aria-label / role="img"
   - every relative href/src points to a file that exists in src/; no "http://" anywhere in src/
   - every data-i18n key and every key in data-i18n-attr exists in all three languages of src/i18n/strings.js, the three languages have exactly the same key set and no empty values (parse the JS object, it is plain JSON-like "key": "value" pairs)
   - list remaining [[FACT:...]] tokens as a WARNING (not a failure), because I still have to type my facts
   - print one line per check (PASS/FAIL/WARN) and exit 1 on any FAIL
2. tests/browser_check.py — a real-browser check with headless Google Chrome (path in env CHROME, default the macOS app path). My idea: serve the repo root with http.server on a free port in a thread, open a harness page tests/harness.html with `chrome --headless --dump-dom --virtual-time-budget=...`, and the harness loads each site page in same-origin iframes (375 px wide and 1280 px wide), clicks the language buttons through contentDocument, and writes results into the DOM, which the Python script parses. Checks I want:
   - AC-01: on index, click lang-kk -> <html lang> is kk, title changes, nav text is Kazakh (e.g. contains "Жобалар")
   - AC-02: after choosing RU, the link to projects.html carries ?lang=ru, and loading projects.html?lang=ru gives lang="ru" and Russian title
   - AC-03: at 375 px, the menu button is visible, nav is hidden; click it -> aria-expanded="true" and 5 nav links visible; document scrollWidth <= clientWidth on every page in all three languages
   - AC-07: on contact.html with RU selected, submit the empty form -> the message field shows the Russian required message and no navigation to mailto happens (stub location assignment somehow, or check that the status text is empty)
   - AC-08: fill valid values and check the mailto: link that would be opened (recipient, subject, body) — you may need a tiny hook; tell me if the code needs a change to be testable and keep that change minimal
   - every page in every language: no visible [data-i18n] element is empty
   Write results to docs/evidence/browser-check.txt as well as stdout, exit 1 on failure.

Keep both scripts readable (I have to explain them at the defence). Please do not change anything in src/ except a minimal testability change if it is really needed, and say exactly what it was. Don't run anything that needs network.
~~~~

## Complete response

~~~~markdown
I wrote both test scripts, but **I haven't run either one**. Running `python3` needed an approval I didn't get, so treat them as untested. `docs/evidence/browser-check.txt` doesn't exist yet.

## Run these

```bash
python3 tests/check_site.py
python3 tests/browser_check.py
```

## What's in `tests/`

| File | What it does |
|---|---|
| `check_site.py` | Runs your static checks, with one PASS/FAIL line per check and a WARN line per FACT token. |
| `browser_check.py` | Starts a local server, runs headless Chrome, prints the results and saves them to the evidence file. |
| `harness.html` | Runs the browser tests for AC-01, 02, 03, 07, 08 and the empty-text check in iframes. |

I added a few checks you didn't list:
- **Static:** the 5 navigation links (`docs/03_design.md` says this script checks them), duplicate translation keys, and the page title and description keys.
- **AC-02:** `?lang=ru` must win over a stored `en`, so the test can't pass from storage alone.
- **AC-07:** a second case with only the message empty, which matches the wording in the requirement.
- **Layout:** no sideways scrolling at 1280 px, or at 375 px with the menu open.

## Changes to `src/`
**None.** `location.href` can't be stubbed, so the harness uses Chrome's Navigation API to catch the `mailto:` navigation, record it and cancel it.

For the defence:
- **Unconfirmed assumption:** I expect Chrome to report `mailto:` navigations this way. If AC-08 fails with `0 mailto: navigations`, this is the first thing to suspect, and AC-07's "no mail draft" pass would mean nothing. We'd then need a small hook in `contact.js`.
- **Sample address:** AC-08 uses `owner@example.com`, set only inside the test frame. It warns while your real email is still a FACT token.
- **Server root:** it serves `src/` as the root, plus the harness, not the whole repo. `404.html` uses `<base href="/">`, so its CSS and scripts wouldn't load otherwise.
- **No network:** Chrome is told to resolve no host other than `127.0.0.1`.

## Things I noticed
1. **`src/css/normalize.css` isn't committed**, although all six pages and `LICENSES.md` refer to it. The link check passes on your laptop if the file is there, but would fail on a fresh clone. Commit it with the site.
2. **Some translations differ from the table in `AGENTS.md`:**

   | Term | `AGENTS.md` | Site |
   |---|---|---|
   | Activities (kk) | Іс-шаралар | Белсенділік |
   | Activities (ru) | Занятия | Увлечения |
   | Completed subjects (kk) | Өтілген пәндер | Оқыған пәндерім |
   | Future plans (kk) | Болашақ жоспарлар | Жоспарлар |

   Decide which wording you want and update the other.
3. **AC-04, 05, 06 and 09 have no browser test.** The static check only confirms that their sections exist, so record manual tests for them in `docs/tests.csv`.

I didn't commit anything. Send me the output of both runs and I'll fix whatever fails.
~~~~

## Output used

`tests/check_site.py`, `tests/browser_check.py` and `tests/harness.html` as written. I liked the extra checks it added on its own (duplicate keys, AC-02 with a stored `en` that `?lang=ru` must override, no overflow with the menu open).

## Problems found

- It did not run the scripts, and the browser check crashed on the first run (exchange 04).
- AC-04, AC-05, AC-06 and AC-09 are content checks it could not automate meaningfully. It suggested manual tests for them, which I added to `tests.csv`.
- The AC-08 check depends on Chrome's Navigation API reporting `mailto:` navigations. It warned about this; I checked that the INFO line really shows the full mailto link, so the test is not passing by accident.

## Changes made

Committed the scripts unchanged ("Add automated checks..."), then the one-line fix from exchange 04 separately. Static check output saved to `docs/evidence/check-site.txt`.

## Verification sources

- Actual runs: `docs/evidence/check-site.txt`, `docs/evidence/browser-check.txt`.
- Python docs for `html.parser` and `http.server`; MDN on the Navigation API `navigate` event.
