# job-feed-starter: fixed + search API + mobile page

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed (206 posts).

## Run
```bash
pip install pytest
pytest -q                 # 12 passed (3 original + 9 new)
python server.py          # http://localhost:8000  (page)  and  /jobs?city=Pune&q=analyst  (API)
```
No other dependencies: the server uses only the Python standard library.

## API
`GET /jobs?city=Pune&q=analyst`

| param | meaning |
|---|---|
| `city` | optional; aliases and any case work (`bangalore` → Bengaluru) |
| `q` | optional; case-insensitive substring of the job title |
| `fresher` | optional, default `true`; `false` returns all 300 de-duplicated posts |

Response: `{"count": 1, "jobs": [{"id", "title", "company", "city", "experience", "posted_on", "url"}]}`, newest first. A bad `fresher` value returns 400.

In Python: `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`.

## Layout
```
jobfeed/feed.py     cleaning + search()  (function names unchanged)
jobfeed/api.py      HTTP handler for /jobs (stdlib)
server.py           local dev server: page + API
api/jobs.py         Vercel serverless entry (same handler)
public/index.html   mobile-first page: city chips + search box, calls /jobs
vercel.json         /jobs -> /api/jobs rewrite, bundles data/ with the function
tests/              test_feed.py (original, untouched) + test_search.py
```

## Deploy (Vercel)
Import the GitHub repo in Vercel with Framework preset **Other** and no build command. `public/` is served as static files and `api/jobs.py` as a Python function. The page lives at `/` and the API at `/jobs`.

See `NOTES.md` for what broke and what changed.
