# Exact initial prompt (implementation, 2026-11-30)

Tool: Claude Code CLI 2.1.332, model claude-sonnet-5-5, run in the repository root with:

```
claude -p --model claude-sonnet-5-5 --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep" < prompt.txt
```

The first usable output (the files it wrote into `src/`) is copied unchanged to [first-output/](first-output/). The full chat is in [ai/exchange-02.md](../../ai/exchange-02.md).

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
