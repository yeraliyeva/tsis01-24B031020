# Deployment and launch

Status: **not deployed yet.** The steps below are the plan; the evidence slots are filled in after the upload. Nothing in this file is claimed before it happens.

## Hosting platforms (all must use HTTPS)

| Platform | Used for | HTTPS |
| --- | --- | --- |
| InfinityFree (free plan, free subdomain) | Hosting the website from `htdocs` | Free SSL certificate issued in the InfinityFree control panel, plus the HTTPS redirect in `src/.htaccess` |
| GitHub | Public repository https://github.com/yeraliyeva/tsis01-24B031020 | Yes |

No other services are used: no CDN, no web fonts, no form service, no analytics.

## Deployment steps

1. Create an InfinityFree account (with a unique password, not stored anywhere in this repository) and a hosting account with a free subdomain, for example `24b031020.free.nf` or another free InfinityFree domain.
2. In the control panel, open **SSL Certificates**, request the free certificate for the subdomain, add the CNAME record it asks for, wait until it is issued, then install it.
3. Run the checks locally: `python3 tests/check_site.py` and `python3 tests/browser_check.py` must have 0 failures, and `grep -rn "\[\[FACT:" src/` must print nothing.
4. Open the File Manager (or FTP), go into `htdocs`, delete the default placeholder file InfinityFree puts there, and upload the **contents** of `src/`: the six HTML files, `favicon.png`, `.htaccess`, and the `css/`, `i18n/`, `js/` folders.
5. Open `http://` and `https://` versions of the address and check that the first redirects to the second.
6. Run the hosted-site checks from [04_testing.md](04_testing.md) and fill in the table there.
7. Create the release tag: `git tag v1.0` and `git push origin v1.0`, then record the SHA from `git rev-parse v1.0`.

## Public URL

[[FACT:SITE_URL]] (filled after step 1)

## Release tag

`v1.0`. Commit SHA: filled after step 7.

## Launch date

Filled after step 4.

## Screenshots

Saved in `docs/evidence/` after deployment, named `deployed-<page>-<lang>-<width>.png`:

| Screenshot | File |
| --- | --- |
| Home, KK, desktop | |
| About, RU, mobile 375 px | |
| Contact, EN, mobile with error message | |
| Browser address bar showing HTTPS | |

Local screenshots of the same pages (before deployment) are in `docs/evidence/local-*.png`.

## Checks on hosted site

See "Tests on the deployed site" in [04_testing.md](04_testing.md): every language, every navigation path, assets, the form and the mobile layout, on the public HTTPS URL.

## Hosting limitations

Known before deployment, from the InfinityFree free plan:

- No PHP `mail()`, which is one reason the contact form opens a public GitHub issue instead (design decision D4).
- InfinityFree adds a browser check (a small JavaScript/cookie test) on the first visit. Some automated tools and very old browsers cannot pass it; the privacy statement mentions the hosting cookie.
- Daily hit limits and occasional slow first responses on the free plan.
- Whether `mod_headers` rules in `.htaccess` (CSP and other headers) are honoured has to be checked on the live site with the browser's network panel; if not, the site still works, only without those headers.
