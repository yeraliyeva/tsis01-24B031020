---
id: 5
date: 2026-11-30
tool: Claude Code CLI 2.1.332 (claude -p, non-interactive)
model: claude-sonnet-5-5 (Sonnet 5.5)
stage: refactoring
---
## Prompt summary

A clean-up pass before adding content: remove unused CSS and dead JavaScript, order `style.css` by section, with a hard rule of no visual or behaviour change and an exact list of what was removed so I could check it.

## Exact prompt

~~~~text
Refactoring request for my TSIS site. The site works and both test scripts pass (python3 tests/check_site.py, python3 tests/browser_check.py: 170 passed). Before I write more content I want the code to be clean, because I have to explain every line at the defence.

Please look at src/css/style.css, src/js/i18n.js, src/js/site.js, src/js/contact.js and the six HTML files, and:
1. remove CSS rules and custom properties that no HTML element uses (check by searching the HTML for each class/selector), and merge duplicated declarations where it makes the file shorter without making it harder to read
2. point out any dead or duplicated JavaScript and remove it
3. make sure the order of sections in style.css is logical (tokens, base, header, cards, forms, footer, mobile, motion) with one short comment per section
Constraints: no visual change and no behaviour change, keep the class names the HTML uses, keep the data-testid / data-section / data-i18n markers, no new files, no frameworks. Don't touch tests/ or docs/. At the end list exactly what you removed or merged and why, so I can verify it; mention anything you were tempted to change but left alone.
~~~~

## Complete response

~~~~markdown
I made the refactor in `style.css` and the three JavaScript files, but **I haven't verified it**. `python3 tests/check_site.py` needed an approval I didn't get, I didn't run `browser_check.py`, and I did no visual comparison. "No visual or behaviour change" rests on reading the code.

## Check this before committing
Besides my edits, `git status` shows changes I didn't make, although the tree was clean when the session started:

- **Modified:** `AGENTS.md`, `README.md`, `tests/browser_check.py`, `tools/build_pdf.py`
- **New, untracked:** `tools/browser.py` (I didn't open it)

They switch the browser scripts to a shared Chromium helper. I left them untouched. If you don't know where they came from, check before running those scripts. Commit them separately from this refactor; the new `browser_check.py` won't work without `tools/browser.py`. Your 170 passes may be from the old version.

## Removed or merged

CSS is 5 lines shorter. **I found no unused custom properties or selectors**: each has a match in the HTML, or is set by JavaScript (`.js`, `.open`, `.reveal`, `.visible`, `aria-invalid`).

| File | Change | Why it should be safe |
|---|---|---|
| `style.css` | Removed the `box-sizing: border-box` rule | `normalize.css` has it and loads first on all six pages |
| `style.css` | Removed `margin: 0` from `body` | Also in `normalize.css` |
| `style.css` | Merged the four shared flex declarations of `.header-row` and `.site-menu` | Same values; the mobile overrides still come later |
| `contact.js` | Removed `field.setCustomValidity('')` (the one dead line) | `errorKey` reads only the value and `typeMismatch`, which a custom message doesn't affect. The next call overwrites the message anyway |
| `contact.js` | Three `aria-invalid` comparisons became `isMarkedInvalid()` | Duplication |
| `site.js` | Two `aria-expanded` checks and one negated check became `isOpen()` | Duplication |
| `i18n.js` | Two `[data-lang]` queries became one `buttons` constant | The buttons are fixed in the HTML |
| `i18n.js` | `window.I18N = { t, apply }` became `{ t }` | I found no outside caller of `apply`; the function itself stays |

The JavaScript is 6 lines **longer** overall because of the two helpers. They remove repetition, not length.

## Reordered
- **Sections:** tokens, base, header, cards, forms, footer, mobile, motion, each with one comment.
- **Merged sections:** "Layout" went into Base, and "Home" (hero and drawing) into Cards.
- **Moved rule:** `.grid.topics` went from the end to just after `.grid`. It still wins because it is more specific.

## Left alone
- **Six HTML files:** unchanged. The repeated header and footer are required without a build step.
- **Serif font settings** shared by headings and `.site-name`, and **border, radius and colour settings** shared by buttons and inputs: merging would tie separate sections together.
- **The repeated `grid-template-columns`:** a new custom property wouldn't make it shorter.
- **Two reduced-motion checks** (CSS and `site.js`): they overlap, but the CSS one also covers printing and a setting changed after load.
- **Guards in `i18n.js`** (storage, `history`, missing key, HTTPS link): defensive, not dead.
- **The repeated `form.opened` line:** a helper would add more than it saves.

## To verify
1. Run both test scripts. `browser_check.py` overwrites `docs/evidence/browser-check.txt`, so check `git diff docs/` afterwards.
2. Compare the pages before and after at desktop width and 375 px.
3. On Contact, submit an empty form, switch language, then correct each field. Errors should translate and then clear, including for an invalid email.
4. Open the mobile menu and close it with the button and with Escape.

`ai/exchange-02.md` says you kept the `setCustomValidity` logic as it was. That describes the earlier exchange, but be ready to explain the removed line at your defence.
~~~~

## Output used

All of it: the reordered `style.css` (tokens, base, header, cards, forms, footer, mobile, motion), removal of the `box-sizing` rule and `body { margin: 0 }` that `normalize.css` already sets, the merged header flex rules, the `isOpen()` and `isMarkedInvalid()` helpers, one `buttons` constant in `i18n.js`, and the removal of the redundant `setCustomValidity('')` call.

## Problems found

- Again it could not run the tests, so "no visual change" was only a claim.
- It noticed uncommitted changes in `tools/` and `tests/` that were not its own (I was switching the browser launcher to headless-only at the same time) and refused to touch them. Correct behaviour, and a reminder to commit before asking an agent to edit.
- The JavaScript got 6 lines longer because of the helpers. I accepted that because each helper replaced a repeated string comparison I would otherwise have to explain three times.
- Narrowing `window.I18N` to `{ t }` could have broken the test harness; I checked with grep that the harness only reads `I18N.t` and the `<html lang>`.

## Changes made

Commit "Refactor CSS and JS without visual change" (separate from the launcher commit, as it suggested).

## Verification sources

- Screenshots of all five pages at 1280 px before and after the refactor (Kazakh, reduced motion): byte-for-byte identical PNG files (`cmp`).
- `tests/check_site.py`: 0 failed; `tests/browser_check.py`: 170 passed, 0 failed.
- `src/css/normalize.css` lines for `box-sizing` and `body { margin: 0 }`.
