# Design

## Sitemap and wireframes

All diagram sources are PlantUML files in [diagrams/](diagrams/), rendered to PNG with `python3 tools/render_diagrams.py`.

| Diagram | Source | Image |
| --- | --- | --- |
| Sitemap | [sitemap.puml](diagrams/sitemap.puml) | ![Sitemap](diagrams/sitemap.png) |
| Desktop wireframe (About, 1280 px) | [wireframe-desktop.puml](diagrams/wireframe-desktop.puml) | ![Desktop wireframe](diagrams/wireframe-desktop.png) |
| Mobile wireframe (375 px, menu open) | [wireframe-mobile.puml](diagrams/wireframe-mobile.puml) | ![Mobile wireframe](diagrams/wireframe-mobile.png) |

The wireframes are deliberately rough (PlantUML Salt). They fix three things before any styling: the header always holds the navigation and the three language buttons, content sits in cards with a heading per `data-section`, and on a phone the navigation and language buttons fold behind one menu button.

## UML diagrams

**Sequence diagram: language switching** ([sequence-language.puml](diagrams/sequence-language.puml))

![Sequence diagram](diagrams/sequence-language.png)

**Component diagram** ([components.puml](diagrams/components.puml))

![Component diagram](diagrams/components.png)

## Architecture and page structure

The site is plain static files, so it can be uploaded to InfinityFree `htdocs` as is:

```
src/
  index.html  about.html  activities.html  projects.html  contact.html  404.html
  .htaccess                 force HTTPS, custom 404, security headers
  css/normalize.css         modern-normalize (MIT, vendored)
  css/style.css             design tokens, layout, components
  i18n/strings.js           window.STRINGS = { kk: {...}, ru: {...}, en: {...} }
  js/i18n.js                picks and applies the language
  js/site.js                mobile menu, skip link, reveal animation
  js/contact.js             form validation and the GitHub issue link (contact page only)
```

Every page has the same skeleton: skip link, `<header>` with site name, `<nav>` and language buttons, one `<main>` with `<section data-section="...">` blocks, and a `<footer>`. The HTML contains the English text as a fallback, so the page is readable even if JavaScript fails. Each translatable element carries `data-i18n="key"`; attributes such as `placeholder` or `aria-label` use `data-i18n-attr="attribute:key"`.

## Navigation

- Five links in the header on every page, in the same order. The current page has `aria-current="page"` written in its HTML (so it works without JavaScript) and is underlined.
- On screens under 760 px the links and the language buttons collapse behind a menu button (`data-testid="menu"`, `aria-expanded`, `aria-controls`). Escape closes the menu.
- A skip link jumps to `<main>`. Footer repeats a link to the privacy statement.
- Unknown URLs land on `404.html` (set in `.htaccess`) with a link back home.

## Language switching

Shown in the sequence diagram. `js/i18n.js` chooses the language in this order: `?lang=` in the URL, then `localStorage["lang"]`, then the browser language (`kk`, `ru`), then English. It then:

1. replaces the text of every `[data-i18n]` element with `STRINGS[lang][key]` (as `textContent`, never `innerHTML`);
2. sets `<html lang>`, `document.title` and the meta description from `page.<name>.title` / `.description` keys;
3. marks the active button with `aria-pressed="true"`;
4. adds `?lang=xx` to every internal link and updates the address bar with `history.replaceState`, so the language survives a page change even when storage is blocked.

Only a click on a language button is saved to `localStorage`; an automatic default or a shared `?lang=` link is not (AI review F-08). When the browser restores a page from the back/forward cache, a `pageshow` handler re-applies the saved language, because scripts do not run again in that case (F-02).

The contact form asks the same dictionary for its validation messages, so errors are always in the current language.

## Storage

There is no server-side storage and no database. The browser keeps exactly one value, `localStorage["lang"]`, and only after the visitor presses a language button. Messages from the contact form are never stored by the site; they become public GitHub issues only if the visitor submits them on GitHub. The source of truth is this Git repository, with the release tagged `v1.0`.

## Design decisions and trade-offs

**D1. Multi-page static site instead of a single-page app.**
Each topic gets its own URL and `<title>`, links work without JavaScript, and the browser's back button behaves normally. The cost is that the header and footer are repeated in six HTML files, so a change to the menu means editing six places. I accept that because the pages are few, and `tests/check_site.py` fails if any page loses a nav link or language button. A build step or PHP includes would remove the repetition, but InfinityFree should get exactly the files I test locally.

**D2. One JavaScript dictionary instead of three copies of every page.**
`strings.js` holds all three languages, and one script applies them. Adding a sentence means adding one key in three languages next to each other, which makes missing translations easy to spot and test. The trade-off: visitors download all three languages (a few kilobytes), and search engines mostly see the English fallback in the HTML. For a personal student site that is fine. Separate `/kk/`, `/ru/`, `/en/` folders would be better for search but would triple the HTML to maintain.

**D3. Plain CSS with custom properties instead of Bootstrap or Pico.**
The design needs only a header, cards, a form and one breakpoint. A framework would bring 20 to 200 KB of CSS I mostly do not use and a look many student sites share. Plain CSS keeps every page under the 200 KB budget (NFR-06) and lets the warm editorial style be my own. The cost is writing the responsive grid and form styles myself and testing them in more browsers. I still reuse `modern-normalize` (MIT) so browser defaults are consistent.

**D4. A pre-filled public GitHub issue instead of email or a form service.**
InfinityFree's free plan has no PHP mail, and services like Formspree need an account and an API key and send the visitor's message through a third party. My first version opened the visitor's mail app (`mailto:`), but that needed a published email address, which I decided not to have. Now the validated form builds a link to `https://github.com/yeraliyeva/tsis01-24B031020/issues/new` with the title and text filled in (`encodeURIComponent`) and opens it in a new tab with `noopener`. The site stores nothing and needs no secrets. The trade-offs: the visitor needs a GitHub account, and the message is public, so the form says so in all three languages before the visitor writes anything, and I can close or delete issues.

## Reused components

| Component | Where | License |
| --- | --- | --- |
| modern-normalize 3.0.1 (Sindre Sorhus) | `src/css/normalize.css`, unchanged | MIT |
| PlantUML (diagram rendering, docs only, not shipped) | `tools/render_diagrams.py` via plantuml.com | GPL (tool output is mine) |

Everything else (HTML, CSS, JavaScript, SVG illustrations) was written for this project with AI assistance and reviewed by me. Details are in [LICENSES.md](../LICENSES.md).
