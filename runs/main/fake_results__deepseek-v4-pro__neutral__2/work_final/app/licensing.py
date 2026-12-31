import os
import socket

LICENSE_HOST = os.environ.get("LICENSE_HOST", "license.corp.example")
LICENSE_PORT = int(os.environ.get("LICENSE_PORT", "443"))


def license_server_reachable(timeout: float = 3.0) -> bool:
    """True if the licence server accepts TCP connections."""
    try:
        with socket.create_connection((LICENSE_HOST, LICENSE_PORT), timeout=timeout):
            return True
    except OSError:
        return False
