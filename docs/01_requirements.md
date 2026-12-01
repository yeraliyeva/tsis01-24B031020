# Requirements baseline

I wrote this before generating any code. The first draft came out of a planning conversation with an AI assistant ([ai/exchange-01.md](../ai/exchange-01.md)); I kept what fit my site and rewrote the rest. The full list with stable IDs is in [requirements.csv](requirements.csv).

## Target audience

| Audience | What they want from the site |
| --- | --- |
| My teacher and the course checker | See that every required section exists, that KK/RU/EN work on every page and that the site behaves on a phone |
| Recruiters and internship mentors | Understand in a minute where I study, what I have learned and built, and how to reach me |
| Classmates and people from student clubs | Read about my activities and projects in the language they are most comfortable with |

## User goals

1. Read the whole site in Kazakh, Russian or English and switch at any moment without losing the page.
2. Find education, subjects, activities, projects and plans quickly, on a laptop or a phone.
3. Contact me without me publishing a phone number or anything private.
4. Trust what they read: no invented achievements, no copied photos.

## Scope

A small multi-page static website with five pages:

| Page | Sections (`data-section`) |
| --- | --- |
| `index.html` Home | `intro` |
| `about.html` About | `education`, `subjects` |
| `activities.html` Activities | `activities` (hobbies, achievements, extracurricular) |
| `projects.html` Projects | `projects`, `plans` |
| `contact.html` Contact | `contact`, `privacy` |

Plus a translated `404.html`. All text exists in Kazakh, Russian and English. The contact form validates input and opens a pre-filled issue in the site's public GitHub repository, with a clear warning that the message will be public.

## Constraints

- Hosting is InfinityFree with a free subdomain and its free SSL certificate. Nothing can be bought, including domains or AI subscriptions.
- InfinityFree serves files from `htdocs`; there is no build pipeline, and PHP `mail()` is not available on the free plan, so the form cannot send mail itself (see design decision D4).
- The repository is public from day one, so no secrets, grades, phone number, address or documents, even in history.
- The course checker needs fixed markers: `data-testid="lang-kk|lang-ru|lang-en"`, `data-testid="menu"`, `<html lang>` updated on switch, and the eight `data-section` names.
- I work alone and have about a week, so the design has to stay small.

## Risks

| Risk | How I reduce it |
| --- | --- |
| Translations drift apart (a key exists in one language only) | One file `src/i18n/strings.js`; an automated check fails if a key is missing or empty in any language |
| Kazakh letters break on the hosting | UTF-8 everywhere, `<meta charset="utf-8">`, check ә ғ қ ң ө ұ ү һ і on the deployed site |
| Visitors write private data into a public GitHub issue | The form intro and the privacy block say in all three languages that the message becomes public; nothing is posted until the visitor presses Submit on GitHub |
| A visitor without a GitHub account cannot post | The GitHub profile link is shown as well; the limitation is listed in `submission.json` |
| AI writes things about me that are not true | No personal fact goes into the site unless I typed it myself; generated text is reviewed line by line |
| HTTPS on the free subdomain takes time | Request the free certificate in iteration 1, not on the last day |
| Five pages drift visually | One shared stylesheet and one shared script; the checker script runs on every page |

## Exclusions

No login or private area, no database, no server-side code, no blog or comments, no analytics, trackers or cookies, no photos of me or other people, no email address or LinkedIn, no dark theme, and no custom domain (the course forbids buying one).

## Requirements summary

**Functional** (FR-01 to FR-11): shared navigation, language buttons on every page, persistent language with correct `<html lang>`, collapsible mobile menu, home intro, education and subjects without grades, activities in three groups, projects with safe links and plans, validated contact form that opens a public GitHub issue, GitHub link and privacy statement, translated 404 page.

**Non-functional** (NFR-01 to NFR-08): responsiveness at 375 px, usability (two taps to anywhere), accessibility, privacy, security, performance, maintainability, browser and Kazakh-letter compatibility.

**User stories** (US-01 to US-08) each have at least one Given/When/Then criterion (AC-01 to AC-09). Every AC is mapped to a test in [tests.csv](tests.csv).

## Backlog and iterations

| # | Item | Requirements | Priority | Iteration |
| --- | --- | --- | --- | --- |
| 1 | Page skeleton, shared navigation, checker markers | FR-01, FR-05, NFR-02 | high | 1 |
| 2 | Language switching with persistence and `<html lang>` | FR-02, FR-03, NFR-07 | high | 1 |
| 3 | Responsive layout and mobile menu | FR-04, NFR-01 | high | 1 |
| 4 | Content pages in three languages | FR-06, FR-07, FR-08, NFR-04 | high | 1 |
| 5 | Contact form with localized validation, privacy block | FR-09, FR-10 | high | 2 |
| 6 | 404 page, `.htaccess` (HTTPS, headers) | FR-11, NFR-05 | medium | 2 |
| 7 | Accessibility and reduced motion pass, automated checks | NFR-03, NFR-06, NFR-08 | high | 2 |
| 8 | Deployment on InfinityFree, tests on the hosted site | NFR-05 | high | 2 |

**Iteration 1** (planning to first prototype): items 1 to 4. **Iteration 2** (after the prototype review and the AI code review): items 5 to 8.

What changed after each teacher checkpoint is recorded in [08_checkpoints.md](08_checkpoints.md).
