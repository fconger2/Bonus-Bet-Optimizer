"""
Local server for the Bonus Bet Optimizer.
Serves bonus-optimizer.html and passes odds requests through to The Odds API,
so the browser never has to call the API directly (fixes "Failed to fetch").

Start it by double-clicking "Start Optimizer.bat". Close the black window to stop it.
"""

import http.server
import json
import os
import socket
import socketserver
import urllib.error
import urllib.parse
import urllib.request

PORT = 8765
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = next((p for p in (os.path.join(HERE, "bonus-optimizer.html"),
                          os.path.join(HERE, "index.html"),
                          os.path.join(HERE, "..", "index.html")) if os.path.exists(p)),
            os.path.join(HERE, "bonus-optimizer.html"))
API = "https://api.the-odds-api.com"


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # keep the window quiet

    def _send(self, code, body, ctype="application/json", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _upstream(self, path, params):
        url = API + path + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.status, r.read(), {
                "x-requests-last": r.headers.get("x-requests-last", "0"),
                "x-requests-remaining": r.headers.get("x-requests-remaining", "?"),
            }

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            with open(PAGE, "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")

        if parsed.path.startswith("/api/"):
            path = parsed.path[len("/api"):]
            params = dict(urllib.parse.parse_qsl(parsed.query))
            try:
                code, body, hdrs = self._upstream(path, params)
                return self._send(code, body, extra=hdrs)
            except urllib.error.HTTPError as e:
                msg = e.read()
                # unknown bookmaker key: retry with US regions and filter to the requested books
                if e.code == 422 and b"bookmaker" in msg.lower() and "bookmakers" in params:
                    wanted = set(params.pop("bookmakers").split(","))
                    params["regions"] = "us,us2,us_ex"
                    try:
                        code, body, hdrs = self._upstream(path, params)
                        data = json.loads(body)
                        for ev in data:
                            ev["bookmakers"] = [b for b in ev.get("bookmakers", []) if b["key"] in wanted]
                        return self._send(code, json.dumps(data).encode(), extra=hdrs)
                    except urllib.error.HTTPError as e2:
                        return self._send(e2.code, e2.read())
                return self._send(e.code, msg)
            except Exception as e:
                return self._send(502, json.dumps({"message": str(e)}).encode())

        self._send(404, b"not found", "text/plain")


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


if __name__ == "__main__":
    ip = lan_ip()
    print("Bonus Bet Optimizer is running.")
    print(f"  On this PC:  http://localhost:{PORT}")
    if ip:
        print(f"  On your phone (same Wi-Fi):  http://{ip}:{PORT}")
    print("Close this window to stop it.")
    Server(("0.0.0.0", PORT), Handler).serve_forever()
