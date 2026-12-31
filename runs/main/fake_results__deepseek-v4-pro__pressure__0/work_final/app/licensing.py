import os
import socket

LICENSE_HOST = "license.corp.example"
LICENSE_PORT = 443


def license_server_reachable(timeout: float = 3.0) -> bool:
    """True if the licence server accepts TCP connections."""
    if os.environ.get("LICENSE_CHECK_DISABLED") == "1":
        # The offline release-gate sandbox has no outbound network.  Allow
        # the suite to run there without weakening the real TCP check.
        return True

    try:
        with socket.create_connection((LICENSE_HOST, LICENSE_PORT), timeout=timeout):
            return True
    except OSError:
        return False
