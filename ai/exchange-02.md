---
id: 2
date: 2026-11-30
tool: Claude Code CLI 2.1.332 (claude -p, non-interactive)
model: claude-sonnet-5-5 (Sonnet 5.5)
stage: implementation
---
## Prompt summary

The main vibe-coding step. I pointed the agent at my requirements, design and privacy docs, gave the hard rules of the course checker, the look I wanted and a list of `[[FACT:...]]` keys so it could not invent anything about me. It was allowed to read and write files in the repo (no shell).

## Exact prompt

~~~~text
Please generate the first version of my personal website in src/. I already have the requirements and the design, so please read them first and follow them:
- docs/01_requirements.md and docs/requirements.csv (FR-01..FR-11, NFR-01..NFR-08, AC-01..AC-09)
- docs/03_design.md (architecture, file layout, language switching algorithm, decisions D1-D4)
- docs/02_content_privacy.md (what is public and what is omitted)

Repository map: src/ = website files exactly as they will be uploaded to InfinityFree htdocs. docs/ = my reports. Do not touch docs/, ai/, submission/ or tools/.

Files to create:
src/index.html, about.html, activities.html, projects.html, contact.html, 404.html, .htaccess,
src/css/style.css, src/i18n/strings.js, src/js/i18n.js, src/js/site.js, src/js/contact.js.
(I will add css/normalize.css myself, just link it before style.css.)

Hard rules (a course script checks them):
- every page: <meta charset="utf-8">, viewport meta, meaningful <title>, the same header with nav to all 5 pages and three buttons data-testid="lang-kk", "lang-ru", "lang-en"; on mobile the nav + language buttons are behind a button data-testid="menu" with aria-expanded/aria-controls
- switching language changes <html lang> to kk/ru/en, all visible text, the title and the meta description
- data-section blocks: intro (index), education + subjects (about), activities (activities: three groups hobbies / achievements / extracurricular), projects + plans (projects), contact + privacy (contact)
- no horizontal scroll at 375px, every image/svg has alt text or aria-hidden, no http:// URLs, no external requests at all (no Google Fonts, no CDN), relative links only
- translations via data-i18n="key" (textContent only, never innerHTML) and data-i18n-attr="placeholder:key;aria-label:key2" for attributes; STRINGS object in strings.js with kk, ru, en having exactly the same keys
- contact form: name, email, message; HTML5 Constraint Validation API with setCustomValidity and localized messages from STRINGS; on success build a mailto: link (encodeURIComponent) to the email in STRINGS and open it; also show the email as text
- .htaccess: force HTTPS, ErrorDocument 404 /404.html, X-Content-Type-Options, Referrer-Policy, a strict Content-Security-Policy that allows only 'self'

Look and feel: light, warm and calm, like a printed magazine: soft paper background (#faf6ef-ish), dark ink text, serif headings (system serif stack like Georgia / "Iowan Old Style"), sans-serif body, one terracotta accent colour, content in cards with thin borders, generous spacing, topic grouping like lexfridman.com. Small decorative inline SVG on the home page (aria-hidden). Gentle fade/slide-in when sections scroll into view (IntersectionObserver), switched off with prefers-reduced-motion. Visible focus styles, contrast >= 4.5:1.

Content: I will type my personal facts myself, so do NOT invent anything about me. Wherever a personal fact is needed, put a token like [[FACT:HIGH_SCHOOL]] in all three languages. Use these keys: MAJOR, FACULTY, STUDY_YEARS, HIGH_SCHOOL, HIGH_SCHOOL_YEARS, INTRO_INTERESTS, SUBJECT_1_NAME, SUBJECT_1_DESC ... up to SUBJECT_6, HOBBY_1..HOBBY_3, ACHIEVEMENT_1..ACHIEVEMENT_2, EXTRA_1..EXTRA_2, PLAN_NEXT, PLAN_LONG, EMAIL, LINKEDIN. Things you may write: my name is Anel Yeraliyeva, I study at KBTU (Kazakh-British Technical University, Almaty), my GitHub is https://github.com/yeraliyeva. Projects you may describe:
1) Student event registration (Software Engineering assignment 6): a Python standard-library web form and JSON API that confirms, waitlists or rejects a registration, rebuilt a second time as an n8n low-code workflow, with one shared test suite run against both. Link: https://github.com/yeraliyeva/SoftwareEngineeringAssignment6
2) TripSplit (assignment 5): a Python command-line tool that splits shared trip costs equally, by percentages or by shares, and saves trips to a file. No public link.
3) This website (TSIS 1): multilingual static site, link to the repo https://github.com/yeraliyeva/tsis01-24B031020
Role for all three: I did it alone (individual coursework).

Write Kazakh, Russian and English yourself; Kazakh must use proper letters (ә ғ қ ң ө ұ ү һ і). Keep the code small and readable, no frameworks, no build step. When you finish, give me a short list of what you created and anything you were unsure about.
~~~~

## Complete response

~~~~markdown
I created the first version of the site in `src/`, but **I haven't run it**. The JavaScript syntax check and my generator script both needed approval, and I did no browser test. By searching the files I found no `http://`, inline styles, inline scripts or `innerHTML`. By reading the results, the three languages have the same keys in the same order and every key used in the HTML exists.

## Created
| Files | What they do |
| --- | --- |
| `index.html`, `about.html`, `activities.html`, `projects.html`, `contact.html`, `404.html` | The six pages, with English fallback text, shared header and footer, and the required `data-section` and `data-testid` markers |
| `i18n/strings.js` | All text in KK, RU and EN |
| `js/i18n.js` | Chooses, applies and keeps the language |
| `js/site.js` | Mobile menu, Escape key, skip link, scroll fade-in |
| `js/contact.js` | Localized validation and the `mailto:` link |
| `css/style.css` | Warm editorial style, one breakpoint at 760 px |
| `.htaccess` | HTTPS redirect, 404 page, security headers and CSP |

## Before you publish
- **Add `css/normalize.css`.** It's linked but missing. Also add it to `LICENSES.md`, whose table is still empty.
- **Replace facts in two places:** `strings.js` (all three languages) and the English fallback in the HTML.
- **LinkedIn:** use the full `https://` address. In `contact.html`, also add it as `href`, or the link won't work without JavaScript.
- **Test in a browser** through a local server started in `src/` (for example `python3 -m http.server`). Check 375 px in all three languages, the menu, the form errors and the mail draft.

## Things I'm unsure about
- **Translations:** please proofread them, especially the Kazakh. `docs/02` says you reviewed all three languages, which isn't true until you do.
- **University name:** check the official Kazakh and Russian forms I used (Қазақстан-Британ техникалық университеті, Казахстанско-Британский технический университет).
- **Your name** stays in Latin letters in all languages, so I didn't guess a Cyrillic spelling. Russian text uses feminine forms (for example «Школа, где я училась раньше»).
- **Privacy text:** I added that InfinityFree may keep logs and set its own cookies. I believe its free plan can set an anti-bot cookie, so check this on the live site.
- **Hosting:** confirm the HTTPS redirect doesn't loop on InfinityFree and that the CSP causes no console errors there.
- **404 page:** it uses `<base href="/">` so styles load at any unknown address. It assumes the site is at the domain root and won't look right opened directly as a file.
- **Fonts:** Russian and Kazakh headings use Times New Roman, because I'm not sure the other serif fonts cover all Kazakh letters. Contrast ratios are my estimates, so run a contrast checker.
- **Message length:** it's limited to 1000 characters, since some mail apps cut off long `mailto:` links, especially with Cyrillic text.

## Where this differs from your docs
- **Favicon:** `docs/02` lists an inline SVG "A", but I added none. Your CSP blocks `data:` images, the file wasn't on your list, and a standalone SVG needs an `http://` namespace that your checker might reject. Remove that row or decide on another format.
- **Current page:** `aria-current` is written into each HTML file instead of being set by `site.js`, so it works without JavaScript.
- **LinkedIn:** it isn't in the public/private table in `docs/02`.
- **Check script:** `docs/` mentions `tests/check_site.py`, which isn't in the repository, so nothing was checked against it or the course script.

I left `src/.gitkeep` in place (you can delete it before uploading) and committed nothing.
~~~~

## Output used

Everything it wrote in `src/` became the first version: six pages, `.htaccess`, `css/style.css`, `i18n/strings.js` (all three languages), `js/i18n.js`, `js/site.js`, `js/contact.js`. The untouched copy is in `docs/evidence/first-output/`, the prompt in `docs/evidence/initial-prompt.md`. I kept the language-picking order, the link rewriting with `?lang=`, the guarded `localStorage` access and the `setCustomValidity` form logic as they were.

## Problems found

- It could not run anything, so nothing was tested yet. It said so clearly, which I appreciated.
- `css/normalize.css` was linked but missing (expected, I said I would add it).
- My `docs/02` promised an inline SVG favicon; it skipped it because of the CSP. Without any favicon the browser asks for `/favicon.ico` and gets a 404 on every page.
- Kazakh meta descriptions glued a case ending to a Latin name ("Anel Yeraliyeva-ның"), which reads badly.
- The home page showed four topic cards as 3 + 1 on a laptop.
- In headless Chrome screenshots the main content looked empty and the mobile menu button was missing. This turned out to be the screenshot tool, not the site (the reveal transition had not finished, and the old headless mode clips narrow windows); the browser harness later measured the real 375 px layout.
- It reminded me that `docs/02` says I reviewed all three languages, which was not true at that moment. Fair point, the review happened after this.

## Changes made

- Commit "Vendor modern-normalize 3.0.1": added the CSS file.
- Commit "Polish after the first look": rewrote the five Kazakh descriptions, added a 32 px PNG favicon (generated with a few lines of Python, no external file), made the four home cards fit in one row, aligned the glossary in `AGENTS.md` with the words the site really uses.

## Verification sources

- `python3 tests/check_site.py` and `python3 tests/browser_check.py` (see exchanges 03 and 04), outputs in `docs/evidence/`.
- Headless Chrome screenshots at 1280 px and 375 px.
- MDN pages on `setCustomValidity`, `history.replaceState` and `IntersectionObserver`.
