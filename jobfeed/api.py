"""HTTP layer for GET /jobs. Standard library only, so it runs locally and on Vercel unchanged."""
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

JOBS = load()  # 325 posts; load once per process
FALSEY = {"0", "false", "no", "off"}


def jobs_response(query_string):
    """Return (status, body_dict) for a /jobs query string. Kept separate from the handler for tests."""
    qs = parse_qs(query_string, keep_blank_values=True)
    get = lambda k: (qs.get(k) or [None])[0]
    fresher = get("fresher")
    if fresher is not None and fresher.lower() not in FALSEY | {"1", "true", "yes", "on", ""}:
        return 400, {"error": "fresher must be true or false"}
    results = search(JOBS, city=get("city"), role_contains=get("q"),
                     fresher_only=not (fresher is not None and fresher.lower() in FALSEY))
    return 200, {"count": len(results), "jobs": results}


class JobsHandler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "public, max-age=60")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path.rstrip("/") in ("/jobs", "/api/jobs"):
            return self._send(*jobs_response(parts.query))
        self._send(404, {"error": "not found", "try": "/jobs?city=Pune&q=analyst"})
