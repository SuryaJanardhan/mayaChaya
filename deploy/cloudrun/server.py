#!/usr/bin/env python3
"""Minimal zero-dependency static server for Cloud Run (serves mayaChaya analytics dashboard)."""
import functools
import http.server
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("0.0.0.0", port), handler)
    print(f"Serving mayaChaya dashboard on 0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
