# Agent instructions

These notes are for any AI coding assistant (and for me) working in this repository. Read them before changing files.

## Scope

A personal website for Anel Yeraliyeva (KBTU), in Kazakh, Russian and English, hosted on InfinityFree over HTTPS.

- `src/` is the website exactly as uploaded to `htdocs`. Static files only: HTML, CSS, JavaScript, `.htaccess`. No build step, no PHP, no external requests (no CDN, no web fonts, no analytics).
- Pages: `index.html` (intro), `about.html` (education, subjects), `activities.html` (activities), `projects.html` (projects, plans), `contact.html` (contact, privacy), `404.html`.
- Out of scope: login, database, server code, photos of people, trackers, cookies.
- Do not edit `docs/requirements.csv`, `docs/tests.csv` or anything in `ai/` unless asked; those are my records.
- Never write personal facts about me. If a fact is missing, use a `[[FACT:KEY]]` token and tell me.

## Commands

```bash
python3 -m http.server 8000 -d src      # preview at http://localhost:8000/
python3 tests/check_site.py             # static checks (markers, links, i18n keys, alt, http://, FACT tokens)
python3 tests/browser_check.py          # headless Chrome: language switching, menu, 375 px overflow
node tests/live_check.mjs               # deployed site: HTTPS, languages, 375 px, assets, headers, 404, form
python3 tools/render_diagrams.py        # docs/diagrams/*.puml -> .png (HTTPS PlantUML server)
python3 tools/build_pdf.py              # submission/01_Report.pdf and 03_AI_Evidence.pdf
```

Requirements: Python 3.9+, a Chromium (the one Playwright caches is used first, otherwise Google Chrome; see `tools/browser.py`, always headless), Node.js (only `npx marked` for the PDF build).

## Conventions

- Every page keeps the same header: skip link, site name, nav with 5 links, buttons `data-testid="lang-kk"`, `"lang-ru"`, `"lang-en"`, and the mobile menu button `data-testid="menu"` with `aria-expanded` and `aria-controls`.
- Translatable text: `data-i18n="key"` (set with `textContent`, never `innerHTML`). Attributes: `data-i18n-attr="placeholder:key;aria-label:key"`. Page title and description: `page.<name>.title` and `page.<name>.description`.
- `src/i18n/strings.js` has the same keys in `kk`, `ru` and `en`, none empty. Key names are dotted and lowercase: `nav.about`, `about.subjects.title`.
- Internal links are relative (`about.html`); `js/i18n.js` adds `?lang=`. All external links use `https://` and `rel="noopener"` when opened in a new tab.
- CSS: design tokens are custom properties at the top of `css/style.css`; one breakpoint at 760 px; animations must respect `prefers-reduced-motion`.
- Images and SVGs: meaningful ones get `alt`/`aria-label`, decorative ones `aria-hidden="true"`.
- Commits: one topic per commit, message says what changed and why.

Terminology (keep translations consistent):

| en | ru | kk |
| --- | --- | --- |
| Home | Главная | Басты бет |
| About | Обо мне | Мен туралы |
| Activities | Увлечения | Белсенділік |
| Projects | Проекты | Жобалар |
| Contact | Контакты | Байланыс |
| Completed subjects | Пройденные предметы | Оқыған пәндерім |
| Plans | Планы | Жоспарлар |

## Acceptance criteria

The work is done when:

1. `python3 tests/check_site.py` and `python3 tests/browser_check.py` pass with no failures.
2. Every acceptance criterion AC-01 to AC-09 in `docs/requirements.csv` has at least one test in `docs/tests.csv` with a result.
3. No `[[FACT:` tokens remain in `src/` before release.
4. The deployed HTTPS site shows all three languages on desktop and at 375 px without horizontal scrolling.

- Public repository: no secrets or private data.
- All hosting platforms, URLs and assets use HTTPS.
