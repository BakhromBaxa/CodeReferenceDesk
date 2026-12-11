"""Local browser interface for the online RAG process."""
import argparse
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.parse import urlsplit

from chat import ReferenceDesk
from encoder import ROOT


def serve(endpoint, port=8765, open_browser=False):
    desk = ReferenceDesk(endpoint)
    media_types = {".css": "text/css", ".js": "text/javascript", ".webp": "image/webp",
                   ".svg": "image/svg+xml", ".ttf": "font/ttf"}
    ui_files = {"/ui/" + path.name: path for path in (ROOT / "ui").iterdir()
                if path.is_file() and path.suffix in media_types}

    class Handler(BaseHTTPRequestHandler):
        def send_data(self, status, value, mime="application/json"):
            data = value if isinstance(value, bytes) else json.dumps(value).encode()
            self.send_response(status)
            textual = mime.startswith("text/") or mime == "application/json"
            self.send_header("Content-Type", mime + ("; charset=utf-8" if textual else ""))
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            route = urlsplit(self.path).path
            if route in {"/", "/index.html"}:
                self.send_data(200, (ROOT / "desk.html").read_bytes(), "text/html")
            elif route in ui_files:
                path = ui_files[route]
                self.send_data(200, path.read_bytes(), media_types[path.suffix])
            elif route == "/api/info":
                self.send_data(200, desk.meta)
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != "/api/ask":
                return self.send_error(404)
            if self.headers.get_content_type() != "application/json":
                return self.send_error(415)
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 16384:
                    raise ValueError()
                obj = json.loads(self.rfile.read(length))
                q, previous = obj["question"], obj.get("previous", "")
                language = obj.get("language", "Python")
                if not isinstance(language, str) or language not in desk.collections:
                    return self.send_data(400, dict(error="Choose one of the six indexed languages."))
                if not all(isinstance(t, str) and len(t) <= 1000 for t in (q, previous)) or not q.strip():
                    raise ValueError()
            except (ValueError, TypeError, KeyError, AttributeError):
                return self.send_data(400, dict(error="Enter a question of 1 to 1,000 characters."))
            try:
                result = desk.ask(q.strip(), previous.strip(), language)
            except (URLError, TimeoutError, RuntimeError, ValueError, KeyError, IndexError) as exc:
                print(f"Generation error: {exc}", file=sys.stderr)
                return self.send_data(503, dict(error="The local model could not answer. Check its terminal and retry."))
            self.send_data(200, result)

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"Code Reference Desk is ready at {url}. Press Ctrl+C to stop.", flush=True)
        if open_browser:
            threading.Timer(0.5, webbrowser.open, args=(url,)).start()
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default="http://127.0.0.1:18766")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    serve(args.endpoint, args.port, args.open)
