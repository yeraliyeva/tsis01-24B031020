# Reflection (400-600 words)

## From first prompt to launch

I started with documents, not code. Before the first prompt that generated anything, I had requirements with IDs, a privacy table and a design with PlantUML diagrams. That turned out to be the most useful decision of the project. The initial prompt could simply say "read these three files and follow them", and the first version came back with the right five pages, the checker markers and a language switcher that worked the way my sequence diagram described. It was not perfect: the Kazakh descriptions glued a case ending onto my Latin name, the favicon from my plan was missing, and the agent had not run a single line of what it wrote.

The biggest change between the first output and the current version is not visual. It is everything around the site: two test scripts, a fixed test tool, sixteen review findings handled one by one, and documentation that now matches the code. The site itself looks almost exactly like the first version; the refactor even produced byte-identical screenshots. What changed is that I can now prove what it does.

## What I verified

I learned to treat every "this should work" from the agent as a hypothesis. The browser check it wrote crashed on its first run because a regular expression matched a comment instead of the results. The explanation it gave for the crash was right, but I only believed it after opening the dumped page myself. During the review I checked each finding against the code before deciding, and rejecting HSTS taught me that a suggestion can be correct in general and still wrong for a free host with a short-lived certificate.

Concretely, I verified language switching, persistence across pages, the mobile menu and the absence of horizontal scrolling for every page in all three languages at 375 and 1280 pixels, the exact `mailto:` link the form builds, error messages in Russian and Kazakh, and that the English text in the HTML matches the dictionary. I also proved the new fallback check by breaking a sentence on purpose and watching it fail.

## Remaining limitations

Being honest about the current state: the site is not deployed yet, so none of the hosted-site checks have been run, and I do not know yet whether InfinityFree honours my `.htaccess` headers. Two acceptance tests (AC-04 and AC-05) fail on purpose, because my personal facts are still placeholders; the page structure is ready, but the words have to come from me, not from a model. Manual testing with another person and the teacher checkpoints have not happened, and the tables for them are empty rather than invented. The contact form depends on the visitor having a mail app, and Kazakh and Russian appear only when JavaScript runs, so search engines will mostly see English. I have tested only in Chromium so far.

## Next improvement

First, the obvious steps: type my facts, deploy, run the hosted checks and the session with a classmate, and record the checkpoints. After that, the improvement I would like most is to generate separate `/kk/`, `/ru/` and `/en/` HTML files from the same dictionary with a small build script. That would give every language its own indexable URL and remove the six copies of the header, which is the maintainability cost I accepted in design decision D1. It would also let the site work fully in all three languages without JavaScript.
