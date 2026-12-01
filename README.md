# TSIS #01 personal website

## Student

Anel Yeraliyeva · 24B031020 · Software Engineering, KBTU (Kazakh-British Technical University)

## Links

- Website: https://yeraliyeva-anel-kbtu.wuaze.com (InfinityFree, HTTPS, deployed 2026-12-01)
- Repository: https://github.com/yeraliyeva/tsis01-24B031020
- Release: tag `v1.0`
- AI tool: Claude Code CLI, model Sonnet 5.5 (see `ai/`)

## Scope

A small, calm personal website in **Kazakh, Russian and English**. It presents my education at KBTU and my previous school, completed subjects, activities and achievements, projects, plans, and a way to contact me, with a short privacy statement.

Five pages plus a 404 page, all static files. Language buttons on every page, choice remembered across pages. Works from 375 px phones to desktop. No login, no database, no photos of people, no trackers. Full requirements: [docs/01_requirements.md](docs/01_requirements.md).

## How to run

Nothing to install for the site itself.

```bash
python3 -m http.server 8000 -d src      # open http://localhost:8000/
python3 tests/check_site.py             # static checks
python3 tests/browser_check.py          # headless Chromium checks (see tools/browser.py)
node tests/live_check.mjs               # the same kind of checks on the deployed HTTPS site (Node 22+)
python3 tools/build_pdf.py              # rebuild the PDFs in submission/ (needs Chromium/Chrome + Node)
<venv>/bin/python tools/build_presentation.py   # rebuild 05_presentation.pptx (needs python-pptx in a venv)
```

**Deploy:** upload the *contents* of `src/` (including `.htaccess`) into `htdocs` on InfinityFree via the File Manager or FTP over TLS, then open the HTTPS address. InfinityFree's FTP refuses `i18n/strings.js` (error 451): upload it as `strings.txt` and rename it on the server. Steps and evidence: [docs/06_deployment.md](docs/06_deployment.md).

## Repository map

| Path | What is inside |
| --- | --- |
| `src/` | The website: 6 HTML pages, `.htaccess`, `css/`, `js/`, `i18n/strings.js` |
| `docs/01_requirements.md` … `08_checkpoints.md` | Report chapters T1–T8, reflection, checkpoints |
| `docs/requirements.csv`, `docs/tests.csv` | Requirements with IDs and the test / traceability table |
| `docs/diagrams/` | PlantUML sources (`.puml`) and rendered PNGs: sitemap, wireframes, sequence, components |
| `docs/evidence/` | Initial prompt, first AI output, test logs, screenshots |
| `ai/` | AI exchanges, exact prompts and complete responses |
| `tests/` | `check_site.py` (static), `browser_check.py` + `harness.html` (headless Chromium, local), `live_check.mjs` (deployed site) |
| `tools/` | Diagram rendering, PDF and presentation build scripts, headless browser launcher |
| `submission/` | The five files for the course form |
| `AGENTS.md` | Rules for AI assistants working here |
| `LICENSES.md` | Sources and licenses of everything reused |

Code in this repository is MIT-licensed (see `LICENSE`); personal texts are mine.

> This repository is public. Never commit passwords, tokens, test logins or private data.
> Every hosting platform and public URL used in this project must work over HTTPS.
