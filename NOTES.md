# NOTES
1. **Broke:** `min_years` took the *last* number (`"0-2 yrs"` → 2), so 0-2 / 1-3 posts were dropped; city aliases were case-sensitive (`bangalore` ≠ `Bangalore`); dedupe compared raw strings, so `DATA ANALYST` and `…?utm_source=feed` copies (J301–J325) slipped through.
2. **Changed:** `min_years` uses `min()`; `normalize_city` lowercases + collapses spaces before alias lookup; dedupe key = casefolded company/title + *normalised* city + URL with `utm_*`/`gclid`/`fbclid`/`ref` stripped.
3. **Why URL is in the key:** 56 company+title+city groups are *different* posts (different link, date, experience). Keying on those 3 fields alone would hide 42 real fresher posts. Fresher feed went 132 → 206.
4. **Also broke:** bare `pytest -q` (as README says) failed with `No module named jobfeed`; added `pyproject.toml` `pythonpath`. `load()` now finds `data/jobs.json` from any working dir.
5. **Built both tracks:** `search()` + stdlib `GET /jobs?city=&q=&fresher=` (JSON `{count, jobs}`, newest first, 400 on bad `fresher`); mobile-first page `public/index.html` that calls the same API, so web and API never disagree.
6. **Tests:** original 3 pass unchanged; added `tests/test_search.py` (9 tests: edge cases, counts, sorting, HTTP).
7. **Not fixed / flagged:** 17 "Senior Software Engineer" posts in the feed are tagged Fresher/0-1 yrs. That's a data question, not a code one, so I didn't filter by title.
8. **Discarded:** a client-side JS copy of the filters (two sources of truth); Flask/FastAPI (stdlib is enough, zero deps).
9. **Not verified by me:** the Vercel config wasn't run on Vercel; page + API checked locally at 390px in Chromium. AI used (Claude): see `PROMPTS.md`.
