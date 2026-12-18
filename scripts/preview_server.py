"""Lightweight local HTTP server supporting both root and repository subdirectory basePath."""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import posixpath
import socketserver
import threading
import webbrowser
from pathlib import Path
from urllib.parse import unquote

from url_utils import resolve_deployment_target

ROOT = Path(__file__).resolve().parent.parent


class BasePathHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str, base_path: str = "", quiet: bool = False, **kwargs) -> None:
        self.base_path = base_path.rstrip("/")
        self.quiet = quiet
        super().__init__(*args, directory=directory, **kwargs)

    def log_message(self, format: str, *args) -> None:
        if not self.quiet:
            super().log_message(format, *args)

    def do_GET(self) -> None:
        if self.base_path and self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", f"{self.base_path}/")
            self.end_headers()
            return
        super().do_GET()

    def translate_path(self, path: str) -> str:
        path = path.split("?", 1)[0].split("#", 1)[0]
        if self.base_path:
            if path == self.base_path:
                path = "/"
            elif path.startswith(self.base_path + "/"):
                path = path[len(self.base_path):]
        trailing_slash = path.rstrip().endswith("/")
        path = posixpath.normpath(unquote(path))
        words = [w for w in path.split("/") if w]
        out_path = str(self.directory)
        for word in words:
            if os.path.dirname(word) or word in (os.curdir, os.pardir):
                continue
            out_path = os.path.join(out_path, word)
        if trailing_slash:
            out_path += os.sep
        return out_path


def start_preview_server(dist_dir: Path, base_path: str = "", port: int = 8080, quiet: bool = False):
    handler = functools.partial(BasePathHandler, directory=str(dist_dir), base_path=base_path, quiet=quiet)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    actual_port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, actual_port


def main() -> None:
    parser = argparse.ArgumentParser(description="Start local preview server respecting basePath.")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    target = resolve_deployment_target(config)
    dist_dir = ROOT / config["build"]["outputDir"]
    httpd, port = start_preview_server(dist_dir, base_path=target.base_path, port=args.port, quiet=False)
    url = f"http://127.0.0.1:{port}{target.base_path}/"
    print(f"Serving {dist_dir} at {url} (Press Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        httpd.shutdown()


if __name__ == "__main__":
    main()
