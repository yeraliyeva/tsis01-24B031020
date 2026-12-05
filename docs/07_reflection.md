# Reflection (400-600 words)

## From first prompt to launch

I started with documents, not code. Before the first prompt that generated anything, I had requirements with IDs, a privacy table and a design with PlantUML diagrams. That turned out to be the most useful decision of the project. The initial prompt could simply say "read these three files and follow them", and the first version came back with the right five pages, the checker markers and a language switcher that worked the way my sequence diagram described. It was not perfect: the Kazakh descriptions glued a case ending onto my Latin name, the favicon from my plan was missing, and the agent had not run a single line of what it wrote.

The biggest change between the first output and the current version is not visual. It is everything around the site: two test scripts, a fixed test tool, sixteen review findings handled one by one, and documentation that now matches the code. The site itself looks almost exactly like the first version; the refactor even produced byte-identical screenshots. What changed is that I can now prove what it does.

## What I verified

I learned to treat every "this should work" from the agent as a hypothesis. The browser check it wrote crashed on its first run because a regular expression matched a comment instead of the results. The explanation it gave for the crash was right, but I only believed it after opening the dumped page myself. During the review I checked each finding against the code before deciding, and rejecting HSTS taught me that a suggestion can be correct in general and still wrong for a free host with a short-lived certificate.

Concretely, I verified language switching, persistence across pages, the mobile menu and the absence of horizontal scrolling for every page in all three languages at 375 and 1280 pixels, the exact GitHub issue link the contact form builds, error messages in Russian and Kazakh, and that the English text in the HTML matches the dictionary. I also proved the new fallback check by breaking a sentence on purpose and watching it fail.

## Remaining limitations

The site is live at https://yeraliyeva-anel-kbtu.wuaze.com since 2026-12-01, and the hosted check now passes all 95 points: the server redirects to HTTPS, honours my `.htaccess` headers and serves the styled 404 page. On launch day one point failed, because the contact form pointed to a GitHub repository I had not created yet; it passed after I created it. Hosting brought its own surprises: the FTP server refused `strings.js` until it was uploaded under another name, and an anti-bot cookie blocks every tool that does not run JavaScript. A classmate tested the live site on a phone only on 2026-12-05 and reported no problems, but I did not note the phone or browser. No teacher checkpoint was held, so that table says so instead of inventing feedback. Contact needs a GitHub account and is public, and Kazakh and Russian appear only when JavaScript runs. I have tested only in Chromium so far.

## Next improvement

First, the obvious steps: test with a classmate in Firefox and Safari and record the checkpoints. After that, the improvement I would like most is to generate separate `/kk/`, `/ru/` and `/en/` HTML files from the same dictionary with a small build script. That would give every language its own indexable URL and remove the six copies of the header, which is the maintainability cost I accepted in design decision D1. It would also let the site work fully in all three languages without JavaScript.
