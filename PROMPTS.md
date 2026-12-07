# Prompts used (AI: Claude)

All the work was done in one Claude session. These are the prompts I sent, word for word.

**Prompt 1:** I pasted the whole task email from Beep (task-round invite with the link to the task page, the deadline and the submission form).

**Prompt 2:** (attached `job-feed-starter.zip`) "do for both frontend and backend"

## What the AI did with those prompts
- Ran the tests (3 failures), read ISSUE.md, and profiled `data/jobs.json` (experience strings, city spellings, URL duplicates) before changing code.
- Found that a company+title+city dedupe key would merge 56 groups of *different* posts and hide 42 fresher posts, so it added the canonical URL to the key.
- Found that a bare `pytest -q` couldn't import `jobfeed` in the original starter, and added `pyproject.toml`.
- Wrote `search()`, the stdlib `/jobs` endpoint, the mobile page, 9 extra tests and NOTES.md. Checked the page in headless Chromium at 390×844 and fixed a doubled "clear" button.
- Couldn't push to GitHub or deploy to Vercel from its sandbox. I did those steps myself.
