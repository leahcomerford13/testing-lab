"""Small local HTTP service for Campus Status testing."""

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


class LocalStatusHandler(BaseHTTPRequestHandler):
    def send_json(self, status_code, payload):
        """Send a status code and a JSON response body."""
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            # A client can disconnect after its request times out.
            pass

    def do_GET(self):
        """Choose a response from the request path and access header."""
        path = urlsplit(self.path).path

        if path == "/api/health":
            return self.send_json(200, {
                "service": "Campus Status",
                "status": "healthy",
                "checks": {"web": "ok", "database": "ok"},
            })
        if path == "/api/health/unavailable":
            return self.send_json(503, {"status": "unavailable"})
        if path == "/api/health/warning":
            return self.send_json(200, {"status": "degraded"})
        if path == "/api/health/slow":
            time.sleep(1.2)  # A slow response for an optional timeout test.
            return self.send_json(200, {"status": "healthy"})

        if path == "/api/admin":
            # These values are classroom examples, never real credentials.
            token = self.headers.get("Authorization", "")
            if token == "Bearer classroom-operator":
                return self.send_json(200, {"access": "granted"})
            if token == "Bearer classroom-viewer":
                return self.send_json(403, {"error": "forbidden"})
            return self.send_json(401, {"error": "authentication_required"})

        return self.send_json(404, {"error": "not_found"})


def main():
    # Bind only to this computer; do not expose the training service publicly.
    server = ThreadingHTTPServer(("127.0.0.1", 8765), LocalStatusHandler)
    print("Service running at http://127.0.0.1:8765", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopping service")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()