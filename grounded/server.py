from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from .aggregate import check
from .render import render

PAGE = Path(__file__).resolve().parents[1] / "ui/index.html"


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        self.reply(PAGE.read_bytes(), "text/html")

    def do_POST(self):
        if self.path != "/check" or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 100000:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            if not all(isinstance(data[k], str) for k in ("policy", "answer")):
                return self.send_error(400)
            result = check(data["policy"], data["answer"])
        except (ValueError, TypeError, KeyError):
            return self.send_error(400)
        self.reply(render(result, True).encode(), "application/json")


def serve():
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("http://127.0.0.1:8765/", flush=True)
        server.serve_forever()
