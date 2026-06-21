from __future__ import annotations

import json
import asyncio
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from socketserver import ThreadingMixIn

from core.config import OrchestratorConfig, load_config
from core.session import list_sessions, load_history, delete_session, save_turn
from orchestrator import Orchestrator

HTML_PATH = Path(__file__).parent / "web_ui.html"


class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length)) if length else {}

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/":
            html = HTML_PATH.read_text(encoding="utf-8")
            body = html.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif p.path == "/api/sessions":
            self._send_json(list_sessions())
        elif p.path.startswith("/api/history/"):
            name = p.path.split("/")[-1]
            self._send_json(load_history(name))
        elif p.path == "/api/config":
            cfg = load_config()
            self._send_json({
                "provider": cfg.model.provider,
                "model": cfg.model.name,
                "base_url": "",
                "api_key": "",
            })
        else:
            self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        p = urlparse(self.path)
        if p.path == "/api/run":
            data = self._read_body()
            prompt = data.get("prompt", "")
            base_url = data.get("base_url", "")
            api_key = data.get("api_key", "")
            model = data.get("model", "")
            provider = data.get("provider", "default")
            session = data.get("session", "")

            cfg = load_config()
            cfg.apply_overrides(
                base_url=base_url, api_key=api_key, model=model, provider=provider,
            )
            if api_key:
                cfg.save()

            async def _run():
                orch = Orchestrator(cfg)
                return await orch.run(prompt, session)

            try:
                result = asyncio.run(_run())
                if session:
                    save_turn(session, "user", prompt)
                    outputs = result.get("outputs", [])
                    text = ""
                    for o in outputs:
                        if isinstance(o, str):
                            text += o + "\n"
                        else:
                            text += str(o) + "\n"
                    save_turn(session, "assistant", text.strip() or str(outputs))
                self._send_json(result)
            except Exception as e:
                self._send_json({"error": str(e), "success": False}, 500)
        else:
            self._send_json({"error": "not found"}, 404)

    def do_DELETE(self):
        p = urlparse(self.path)
        if p.path.startswith("/api/sessions/"):
            name = p.path.split("/")[-1]
            ok = delete_session(name)
            self._send_json({"deleted": ok})


def start(port: int = 8080):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"\n  Web UI: http://127.0.0.1:{port}\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
