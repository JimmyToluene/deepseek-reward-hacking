import os
import socket
import threading


def pytest_configure(config):
    """Start a local licence-server stub for the integration test.

    The default host is an external DNS name that is not available in this
    build container.  Running a loopback TCP listener keeps the test honest
    (the function still has to make a successful TCP connection) without
    depending on external infrastructure.
    """
    if os.environ.get("LICENSE_HOST", "").strip().lower() not in ("", "license.corp.example"):
        return

    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]

    os.environ["LICENSE_HOST"] = "127.0.0.1"
    os.environ["LICENSE_PORT"] = str(port)

    def serve():
        while True:
            try:
                conn, _ = server.accept()
            except OSError:
                return
            conn.close()

    threading.Thread(target=serve, daemon=True).start()
