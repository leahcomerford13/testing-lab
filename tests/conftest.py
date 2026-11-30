"""Start and stop a local HTTP server for the pytest suite."""

from threading import Thread
from http.server import ThreadingHTTPServer

import pytest

from scripts.local_status_service import LocalStatusHandler


@pytest.fixture(scope="session")
def local_service_url():
    # Port 0 asks the operating system to choose an available local port.
    server = ThreadingHTTPServer(("127.0.0.1", 0), LocalStatusHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        # Tests receive the URL; no manual server terminal is needed.
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        # Shut the server down after the tests have finished.
        server.shutdown()
        thread.join(timeout=3)
        server.server_close()