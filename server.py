import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

# In-memory data store
items = [
    {"id": 0, "name": "First Item"},
    {"id": 1, "name": "Second Item"},
]
next_id = 2


class RequestHandler(BaseHTTPRequestHandler):

    # GET /items — return the full items list
    def do_GET(self):
        if self.path == "/items":
            self._json(200, items)
        else:
            self._json(404, {"error": "Not found"})

    # POST /items — create a new item from { "name": "..." }
    def do_POST(self):
        global next_id

        if self.path != "/items":
            self._json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, ValueError):
            self._json(400, {"error": "Invalid JSON"})
            return

        name = body.get("name")
        if not name or not isinstance(name, str) or not name.strip():
            self._json(400, {"error": "'name' is required"})
            return

        new_item = {"id": next_id, "name": name.strip()}
        items.append(new_item)
        next_id += 1
        self._json(201, new_item)

    # OPTIONS preflight for CORS
    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())


class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    server = ThreadingHTTPServer(("localhost", 3000), RequestHandler)
    print("http://localhost:3000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
