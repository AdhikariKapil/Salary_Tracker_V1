import json
from http.server import BaseHTTPRequestHandler, HTTPServer

STORE: dict[str, dict] = {}


class NewsdStubHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self._send_json(200, {"status": "ok", "keys": list(STORE.keys())})
        doc = STORE.get(self.path)
        if doc is None:
            return self._send_json(404, {"detail": "Document not cached in newsd"})
        return self._send_json(200, doc)

    def do_PUT(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        STORE[self.path] = json.loads(raw)
        return self._send_json(200, {"pushed": self.path})


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), NewsdStubHandler)
    print("newsd stub listening on: 8080", flush=True)
    server.serve_forever()
