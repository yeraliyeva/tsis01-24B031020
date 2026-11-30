# Content, privacy and ethics

## Content inventory (kk, ru, en)

Every visible sentence lives once in `src/i18n/strings.js`, under the same key for `kk`, `ru` and `en`. The automated check (`tests/check_site.py`) fails if a key is missing or empty in any language, so the three versions always have the same structure. The interface texts were drafted with AI help; I reviewed and corrected all three languages myself, and every personal fact is typed by me.

| Page / block | Content | kk | ru | en | Source and owner |
| --- | --- | --- | --- | --- | --- |
| All pages: header, nav, footer | Site name, 5 nav labels, language buttons, menu button label, skip link, footer line | yes | yes | yes | Written by me |
| All pages: `<title>`, meta description | One title and one description per page | yes | yes | yes | Written by me |
| Home `intro` | Name, one-paragraph introduction, links to other pages | yes | yes | yes | Written by me |
| About `education` | KBTU, my major, years, previous high school | yes | yes | yes | My own facts |
| About `subjects` | Completed subjects, one line each, no grades | yes | yes | yes | My own description of courses |
| Activities `activities` | Hobbies, achievements, extracurricular activities | yes | yes | yes | My own facts |
| Projects `projects` | Course projects: event registration (Assignment 06), TripSplit (Assignment 05), this website | yes | yes | yes | My own code; links only to my public repositories |
| Projects `plans` | Next year and longer-term plans | yes | yes | yes | Written by me |
| Contact `contact` | Public email, GitHub link, contact form labels, placeholders, validation messages | yes | yes | yes | Written by me |
| Contact `privacy` | Short privacy statement | yes | yes | yes | Written by me |
| 404 page | Error title, explanation, link home | yes | yes | yes | Written by me |
| Decorative illustrations | Inline SVG shapes (paper, leaf, dots) | n/a | n/a | n/a | Drawn by me in SVG, no external source |
| Fonts | System serif and sans-serif stacks only, nothing downloaded | n/a | n/a | n/a | Operating system fonts |
| Favicon | `favicon.png`, a 32 px terracotta circle generated with a few lines of Python | n/a | n/a | n/a | Made by me |

There are no photographs, certificates, logos of other organisations or third-party icons on the site. Reused code is listed in [LICENSES.md](../LICENSES.md).

## Public / private / omitted

| Personal detail | Decision | Why |
| --- | --- | --- |
| Full name (Anel Yeraliyeva) | public | It is a personal website; the name is the point |
| University (KBTU), major, year of study | public | Required by the assignment, not sensitive |
| Previous high school (name and city only) | public | Required; city level is broad enough |
| Completed subjects | public | Required; names and short descriptions only |
| Grades, GPA, transcripts, diplomas | omitted | Forbidden by the brief and not needed |
| Student ID number | public (repository name only) | The course requires the repository name `tsis01-24B031020`, and the Projects page links to it. The ID is not written in any page text. I accept this; the ID alone gives no access to anything |
| Hobbies, achievements, activities | public | Only things I am happy to talk about in an interview |
| Public email address | public | A separate address used only for this site |
| GitHub profile | public | Already public |
| Personal email, phone number, home address, date of birth | omitted | Not needed for contact; easy to misuse |
| Photos of me | omitted | I prefer not to publish my face; no authenticated area exists to protect them |
| Photos or names of friends, teammates, teachers | omitted | I did not ask for permission, so none are published |
| Course group name | public in `submission.json` only | The course requires it in `submission.json`, which is in the public repository. It is not shown on the site and is not sensitive |

## Permissions

The site does not mention or show any other person by name or photo, so no permissions were needed. Team projects are described from my own role only. If I add a team photo or a teammate's name later, I will ask that person in writing first and note it here.

## Risk assessment: oversharing, copyright, false claims, bias, account security

| Risk | What could happen | What I did |
| --- | --- | --- |
| Oversharing | Small details (school + year + city + photo) together make me easy to find or impersonate | No photo, no phone, no address, no date of birth; only city-level school info; reviewed every page against the table above |
| Copyright | Copying a template, photo or icon without a license | All illustrations are my own inline SVG; reused code is MIT-licensed and listed in LICENSES.md; no stock photos |
| False claims | AI-generated text that invents achievements or skills | The AI only wrote layout and placeholder text; every personal fact was written by me and checked again before launch; anything not true was removed |
| Bias in generated text | Generated descriptions sounding generic, boastful, or gendered ("passionate young woman...") | I rewrote the intro and descriptions in a neutral voice and removed adjectives I would not use myself |
| Translation errors | Machine translation changing the meaning in Kazakh or Russian | I reviewed all three languages myself and kept the same terms for the same things (glossary in `AGENTS.md`) |
| Account security | Someone takes over GitHub or InfinityFree and replaces the site | Launch checklist: two-factor authentication on GitHub, a unique InfinityFree password kept outside the repository, no credentials in the repository or its history (checked with `git log -p` search) |
| Spam and phishing | A public email address gets scraped | Separate address for the site; the form opens the visitor's own mail app, so nothing is stored on my server |

## Contact method

The Contact page shows a public email address and my GitHub profile. The contact form does not send anything by itself: after validation it opens the visitor's mail app with a prepared message, and the visitor decides whether to send it. That means the site stores no messages, needs no database and has no server code that could leak data. The only thing kept in the browser is the language the visitor chose with a button (`localStorage`), and the privacy statement says so.
