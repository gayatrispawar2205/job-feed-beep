"""Local dev server: GET /jobs (JSON API) and the page at /.  Run: python server.py  ->  http://localhost:8000"""
import os, sys
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

from jobfeed.api import JobsHandler

PUBLIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")


class DevHandler(JobsHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            with open(os.path.join(PUBLIC, "index.html"), "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        return super().do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8000))
    print(f"Serving on http://localhost:{port}  (try /jobs?city=Pune&q=analyst)")
    ThreadingHTTPServer(("0.0.0.0", port), DevHandler).serve_forever()
