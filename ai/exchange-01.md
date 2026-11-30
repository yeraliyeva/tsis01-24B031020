---
id: 1
date: 2026-11-30
tool: Claude Code CLI 2.1.332 (claude -p, non-interactive)
model: claude-sonnet-5-5 (Sonnet 5.5)
stage: planning
---
## Prompt summary

Before writing any code I asked for a requirements baseline: audiences, scope, risks, at least 8 FR and 6 NFR, 6+ user stories with Given/When/Then criteria and a backlog in two iterations. I gave it the assignment rules, the checker markers and my idea of a small multi-page static site.

## Exact prompt

~~~~text
Hi! I'm a 3rd-year student at KBTU and I'm starting TSIS #01 for my Software Engineering course. I need to plan before writing any code, so please help me with the requirements baseline only (no code yet).

The assignment: build and publish an original personal website through a vibe-coding workflow. It must:
- support Kazakh, Russian and English completely (nav, buttons, validation messages, page titles/meta), switchable from every main page
- work on desktop and mobile (no horizontal scroll at 375px)
- present: education (KBTU, my major, previous high school), completed subjects, hobbies/achievements/extracurricular activities, projects, future plans, contact + short privacy statement
- be hosted on InfinityFree (free subdomain, HTTPS), static files uploaded to htdocs
- no grades, phone, home address or documents published; login is optional and I don't plan one
- the course checker needs data-testid="lang-kk|lang-ru|lang-en" buttons, data-testid="menu" for a mobile menu button, <html lang> updated on switch, and data-section blocks: intro, education, subjects, activities, projects, plans, contact, privacy

My idea: a small multi-page static site (index, about, activities, projects, contact) with a light, calm "editorial" look. No framework build step, because InfinityFree only serves files. The free plan has no PHP mail(), so the contact form would just open the visitor's mail app.

Please give me:
1. target audience and their goals (2-3 audiences max)
2. scope, constraints, risks (with a mitigation each) and explicit exclusions
3. at least 8 functional and 6 non-functional requirements (must cover responsiveness, usability, accessibility, privacy, security, performance, maintainability) with IDs FR-01.., NFR-01..
4. at least 6 user stories (US-01..) each with one Given/When/Then acceptance criterion (AC-01..)
5. a small prioritized backlog split into 2 iterations

Keep it short and concrete, tables are fine. I will rewrite it in my own words.
~~~~

## Complete response

~~~~markdown
# TSIS #01 requirements baseline (draft)

## 1. Target audience

| Audience | Goals |
|---|---|
| Course instructor and checker | Verify that required sections, languages, mobile layout and test IDs work |
| Recruiters and internship mentors | Quickly assess education, subjects, projects and plans, then get in touch |
| Classmates and student club peers (KZ/RU/EN speakers) | Learn about activities and projects in their preferred language |

## 2. Scope, constraints, risks, exclusions

**In scope:** five static pages in KK, RU and EN, responsive layout, `mailto:` contact form, privacy statement, HTTPS deployment.

| Page | `data-section` blocks |
|---|---|
| index | `intro` |
| about | `education`, `subjects`, `plans` |
| activities | `activities` (including hobbies and achievements) |
| projects | `projects` |
| contact | `contact`, `privacy` |

**Constraints**
- Static HTML, CSS and JavaScript only, uploaded to InfinityFree `htdocs`; no build step.
- No PHP `mail()`, so the form opens the visitor's mail app.
- Public repository; no grades, phone, home address or documents.
- HTTPS for the host, URLs and assets.

| Risk | Mitigation |
|---|---|
| Checker expects all sections on one URL | Ask the instructor before design; the fallback is a single-page `index` |
| InfinityFree's browser check may block automated tools | Deploy a test page in iteration 1 and confirm the checker can reach it |
| HTTPS setup or DNS propagation takes time | Create the subdomain and certificate in iteration 1 |
| Translations are missing or inconsistent | Keep one translation file and check that all three languages have the same keys |
| `mailto:` does nothing without a mail app | Also show the email address as selectable text |
| Published email attracts spam | Use a dedicated address |
| Repeated navigation drifts between pages | Share CSS and JavaScript; check every page against one checklist |
| AI invents facts or achievements | Verify all content yourself before publishing |

**Exclusions:** login, database, server-side code, CMS, blog, comments, analytics, advertising, tracking cookies, dark theme, custom paid domain.

## 3. Requirements

| ID | Functional requirement | Priority |
|---|---|---|
| FR-01 | Every page has navigation to all five pages | Must |
| FR-02 | Every page has `lang-kk`, `lang-ru` and `lang-en` test ID buttons that switch all text, including validation messages, title and meta description | Must |
| FR-03 | Switching updates `<html lang>`, and the choice persists across pages and reloads | Must |
| FR-04 | On narrow screens, a button with `data-testid="menu"` opens and closes the navigation | Must |
| FR-05 | The site shows an introduction and education: KBTU, major, previous high school | Must |
| FR-06 | The site lists completed subjects without grades, and future plans | Must |
| FR-07 | The site presents hobbies, achievements and extracurricular activities | Must |
| FR-08 | Each project shows a title, description, own role and an HTTPS link if one exists | Must |
| FR-09 | The contact form validates input and opens the mail app with a prefilled subject and body | Must |
| FR-10 | The contact page shows the email address and a short privacy statement | Must |
| FR-11 | All required blocks carry the matching `data-section` value | Must |

| ID | Area | Non-functional requirement |
|---|---|---|
| NFR-01 | Responsiveness | No horizontal scroll at 375px; layout also works at 1440px, in all languages |
| NFR-02 | Usability | Any page is reachable in at most 2 taps; the current page and language are marked |
| NFR-03 | Accessibility | Keyboard operable, visible focus, labelled fields, alt text, contrast at least 4.5:1 for normal text; Lighthouse Accessibility at least 90 |
| NFR-04 | Privacy | No prohibited personal data (including in file metadata), no trackers; the statement explains email use and the stored language choice |
| NFR-05 | Security | HTTPS only, no mixed content, no secrets in the repository, user input never inserted as HTML |
| NFR-06 | Performance | Mobile Lighthouse Performance at least 90; each page under 500 KB |
| NFR-07 | Maintainability | Shared CSS and JavaScript, one translation source, README with run and deploy steps |
| NFR-08 | Compatibility | Works in current Chrome, Firefox and Safari; Kazakh letters render correctly |

## 4. User stories and acceptance criteria

| Story (links) | Acceptance criterion |
|---|---|
| **US-01** As a visitor, I want to choose my language so that I can understand the site (FR-02, FR-03) | **AC-01** Given the home page in English, when I select KK and open Projects, then its text and title are in Kazakh and `<html lang="kk">` |
| **US-02** As a mobile visitor, I want a compact menu so that I can navigate easily (FR-04, NFR-01) | **AC-02** Given a 375px screen, when I tap the menu button, then all page links appear without horizontal scroll |
| **US-03** As a recruiter, I want to see education and subjects so that I can judge background (FR-05, FR-06) | **AC-03** Given the home page, when I open About, then I see KBTU, major, high school and subjects, with no grades |
| **US-04** As a recruiter, I want to review projects so that I can assess skills (FR-08) | **AC-04** Given the Projects page, when I read a project, then I see its title, description and my role |
| **US-05** As a peer, I want to see activities so that I can find shared interests (FR-07) | **AC-05** Given any page, when I open Activities, then hobbies, achievements and extracurriculars are shown under headings |
| **US-06** As a visitor, I want to send a message so that I can contact the student (FR-09) | **AC-06** Given valid form fields and a configured mail app, when I submit, then a draft opens with recipient, subject and body filled |
| **US-07** As a visitor, I want clear errors so that I can fix my input (FR-09) | **AC-07** Given RU is selected and the message is empty, when I submit, then a Russian error appears and no draft opens |
| **US-08** As a privacy-conscious visitor, I want to know how data is used so that I can decide whether to write (FR-10, NFR-04) | **AC-08** Given the Contact page, when I read the privacy block, then it explains what happens to my message and what the browser stores |

## 5. Prioritized backlog

| Order | Item | Requirements | Priority | Iteration |
|---|---|---|---|---|
| 1 | Page skeleton, navigation, test attributes | FR-01, FR-11 | Must | 1 |
| 2 | Test deployment with HTTPS and checker access | NFR-05 | Must | 1 |
| 3 | Language switching and persistence | FR-02, FR-03 | Must | 1 |
| 4 | Responsive layout and mobile menu | FR-04, NFR-01 | Must | 1 |
| 5 | Core content in three languages | FR-05 to FR-08 | Must | 1 |
| 6 | Contact form, validation, privacy statement | FR-09, FR-10 | Must | 2 |
| 7 | Accessibility, privacy and security checks | NFR-03 to NFR-05 | Must | 2 |
| 8 | Visual polish, performance, browser testing | NFR-02, NFR-06, NFR-08 | Should | 2 |
| 9 | README, final deployment, evidence | NFR-07 | Must | 2 |

**Before design:** ask your instructor whether the checker accepts `data-section` blocks spread across several pages. Also confirm the numeric targets (Lighthouse 90, 500 KB); I proposed them, and they aren't from your assignment.

I didn't change any files. When you rewrite this, the prose goes in `docs/01_requirements.md`; `docs/requirements.csv` expects `id,type,parent,text,priority,iteration`, where each AC's parent can be its US.
~~~~

## Output used

- The three audiences (teacher/checker, recruiters, classmates) went into `docs/01_requirements.md` almost unchanged.
- Most risks and mitigations, especially "show the email as text too, because mailto does nothing without a mail app" and "one translation file, same keys in all languages".
- The structure of the FR/NFR lists and the idea of one AC per story. I rewrote every line in my own words in `docs/requirements.csv` and split two of its stories differently.
- The two-iteration backlog order.

## Problems found

- The first risk ("checker expects all sections on one URL, ask the instructor") is already answered by the Submission Guide: data-section blocks "may be on one page or several". I dropped it.
- It put `plans` on the About page. I want plans next to projects, because both talk about where I am going.
- The numeric targets (Lighthouse 90, 500 KB) were invented by the model, as it admitted itself. I kept a size limit but made it my own (200 KB, no external requests) because I can actually measure that.
- "Dark theme" listed as an exclusion is fine, but "custom paid domain" is not really my choice, the course forbids buying one. I phrased it as a course constraint.
- AC-06 in the answer (mail draft opens) cannot be tested without a configured mail app. I made it testable by checking the generated mailto: link.

## Changes made

Rewrote everything into `docs/01_requirements.md` and `docs/requirements.csv` (11 FR, 8 NFR, 8 US, 9 AC). Added FR-11 (translated 404 page) and NFR-08 (Kazakh letters render), which the model did not mention. Moved `plans` to the Projects page.

## Verification sources

- TSIS #01 Submission Guide (website rules, CSV format, "may be on one page or several").
- Lesson 14 slides, T1 and "Required website content".
- InfinityFree knowledge base on the free plan not supporting PHP mail().
