"""Minimal HTTP API for the job feed: GET /jobs?city=Pune&q=analyst"""
import argparse
import json
import logging
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

logger = logging.getLogger(__name__)


class BadRequest(ValueError):
    """Client input error, reported as HTTP 400."""


def parse_query(query):
    """Turn the /jobs query string into keyword arguments for search()."""
    params = parse_qs(query, keep_blank_values=True)

    def single(name):
        values = params.get(name)
        if values is None:
            return None
        if len(values) > 1:
            raise BadRequest(f"Query parameter '{name}' must be given at most once")
        return values[0]

    return {"city": single("city"), "role_contains": single("q")}


def make_handler(jobs):
    """Build a request handler that serves the given, already loaded, jobs."""

    class JobsHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path.rstrip("/") != "/jobs":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            try:
                kwargs = parse_query(url.query)
            except BadRequest as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            try:
                results = search(jobs, **kwargs)
            except Exception:
                logger.exception("search failed for %s", self.path)
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Internal server error"}
                )
                return
            self._send_json(HTTPStatus.OK, results)

        def _method_not_allowed(self):
            self._send_json(
                HTTPStatus.METHOD_NOT_ALLOWED, {"error": "Method not allowed"}, {"Allow": "GET"}
            )

        do_POST = do_PUT = do_PATCH = do_DELETE = _method_not_allowed

        def _send_json(self, status, payload, headers=None):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

    return JobsHandler


def main():
    parser = argparse.ArgumentParser(description="Serve the job feed over HTTP.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)

    jobs = load(DATA_PATH)  # fail fast at startup if the data file is missing or invalid
    server = ThreadingHTTPServer((args.host, args.port), make_handler(jobs))
    logger.info("Serving %d jobs on http://%s:%d/jobs", len(jobs), args.host, args.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
