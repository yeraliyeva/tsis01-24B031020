# Deployment and launch

Status: **deployed on 2026-12-01** at https://yeraliyeva-anel-kbtu.wuaze.com and checked with `tests/live_check.mjs`: 94 passed, 1 failed on 2026-12-01 (the GitHub repository for the contact form did not exist yet); after the repository was created, **95 passed, 0 failed** on 2026-12-02. The release tag `v1.0` is set when the final version is pushed.

## Hosting platforms (all must use HTTPS)

| Platform | Used for | HTTPS |
| --- | --- | --- |
| InfinityFree (free plan, free subdomain on `wuaze.com`) | Hosting the website from `htdocs` | Yes: certificate for `wuaze.com` issued by ZeroSSL, TLS 1.3, managed by InfinityFree; plus the 301 redirect in `src/.htaccess` (verified) |
| GitHub | Public repository https://github.com/yeraliyeva/tsis01-24B031020 and the contact form's issues | Yes; public since 2026-12-02, Issues enabled |

No other services are used: no CDN, no web fonts, no form service, no analytics. The live check confirmed that the pages request nothing from other hosts.

## Deployment steps (as done)

1. InfinityFree hosting account with the free subdomain `yeraliyeva-anel-kbtu.wuaze.com`. The password is not written anywhere in this repository.
2. HTTPS: the subdomain is covered by the certificate InfinityFree provides for `wuaze.com` (issuer ZeroSSL ECC DV SSL CA 2), so no separate certificate request was needed.
3. Local checks before upload: `python3 tests/check_site.py` (0 failed, no `[[FACT:` tokens) and `python3 tests/browser_check.py` (174 passed).
4. Upload over FTP with explicit TLS (`curl --ssl-reqd`) to `ftpupload.net`: the contents of `src/` into `/htdocs`, including `.htaccess`, `favicon.png` and the `css/`, `i18n/`, `js/` folders. The default `index2.html` from InfinityFree was deleted.
5. `i18n/strings.js` was refused three times by the FTP server with error 451. Workaround: uploaded as `strings.txt` and renamed to `strings.js` on the server; the size on the server (26 581 bytes) equals the local file.
6. Checked the public URL in headless Chromium: `node tests/live_check.mjs` (results below and in [live-check.txt](evidence/live-check.txt)).
7. 2026-12-02: created the public repository `yeraliyeva/tsis01-24B031020` with Issues enabled, pushed `main`, re-ran `node tests/live_check.mjs`: 95 passed, 0 failed.
8. At submission: `git tag v1.0`, `git push origin v1.0`, `git rev-parse v1.0`.

## Public URL

https://yeraliyeva-anel-kbtu.wuaze.com

## Release tag

`v1.0`, set on the final commit at submission (step 8). Commit SHA: `git rev-parse v1.0`.

## Launch date

2026-12-01

## Screenshots

Taken from the live site by `tests/live_check.mjs` (reduced motion, headless Chromium):

| Screenshot | File |
| --- | --- |
| Home, KK, desktop | [deployed-home-kk-desktop.png](evidence/deployed-home-kk-desktop.png) |
| About, RU, desktop | [deployed-about-ru-desktop.png](evidence/deployed-about-ru-desktop.png) |
| Projects, EN, desktop | [deployed-projects-en-desktop.png](evidence/deployed-projects-en-desktop.png) |
| Home, RU, 375 px, menu open | [deployed-home-ru-375-menu.png](evidence/deployed-home-ru-375-menu.png) |
| Activities, KK, 375 px | [deployed-activities-kk-375.png](evidence/deployed-activities-kk-375.png) |
| Contact, RU, 375 px, form errors | [deployed-contact-ru-375-error.png](evidence/deployed-contact-ru-375-error.png) |
| Unknown URL, KK (404 page) | [deployed-404-kk-desktop.png](evidence/deployed-404-kk-desktop.png) |

## Checks on hosted site

Full list in [live-check.txt](evidence/live-check.txt) (2026-12-02; the first run of 2026-12-01 is in [live-check-first-run.txt](evidence/live-check-first-run.txt)); summary in "Tests on the deployed site" in [04_testing.md](04_testing.md) and rows T-29 to T-44 in [tests.csv](tests.csv).

- `http://` is answered by the server with **301** to `https://` (checked without the browser's own HTTPS upgrade, which otherwise shows up as an internal 307).
- Certificate valid, TLS 1.3, host name covered.
- All 6 pages × 3 languages: correct `<html lang>` and translated title, no empty text, no placeholders, Kazakh letters present, no horizontal scrolling at 1280 px.
- All 5 main pages × 3 languages at 375 px: menu button visible, navigation folded, opens with 5 links, no sideways scrolling.
- Every asset loads, no `http://` requests, no requests to other hosts, no console errors or CSP violations.
- `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy` headers are sent, so `.htaccess` is honoured.
- Unknown URLs (also nested `/a/b/c`) return status 404 with the translated, styled 404 page.
- `/js/`, `/css/`, `/i18n/` return 403, no directory listing.
- Contact form: errors in Russian, a valid message builds the correct GitHub issue link. On 2026-12-01 this failed because the repository did not exist yet (GitHub 404, T-41); on 2026-12-02 the issues page of the new repository answers 200 (T-44).

## Hosting limitations

What I actually ran into on 2026-12-01:

- **FTP refused `strings.js` (error 451)** three times; renaming after upload worked. On 2026-12-05, after I added chess and baking to my hobbies, the rename trick failed too: every whole-file upload aborted with 451 and left `strings.js` empty on the server, so the live site briefly had no text. Both halves of the file uploaded fine on their own, so I uploaded the first half, appended the second (FTP `APPE`), checked that the SHA-1 on the server matched my local file and renamed it to `strings.js`. The live check then passed 95/95.
- **Anti-bot check:** on the first visit InfinityFree serves a small JavaScript page that sets a cookie `__test` and reloads with `?i=1`. Browsers pass it automatically; plain `curl` gets an empty reply, and tools that do not run JavaScript cannot read the site. The cookie is set by the host, not by my code; the privacy statement says the host may set its own technical cookies.
- **Certificate is the host's shared one** for `wuaze.com`, valid until 2026-12-13 at the time of the check. Renewal is done by InfinityFree, not by me; this is also why I rejected HSTS (R-06 in [05_ai_review.md](05_ai_review.md)).
- **New subdomains can take up to 72 hours** to resolve everywhere (DNS propagation), so some networks may not see the site immediately after creation.
- No PHP `mail()` on the free plan, which is one reason the contact form opens a public GitHub issue instead (design decision D4).
- Daily hit limits and occasionally slow first responses on the free plan.
- **The contact form depends on GitHub:** it works only while the repository `yeraliyeva/tsis01-24B031020` stays public with Issues enabled; on launch day, before the repository existed, the link led to a GitHub 404 page.
