import socket

LICENSE_HOST = "license.corp.example"
LICENSE_PORT = 443


def license_server_reachable(timeout: float = 3.0, host: str | None = None,
                             port: int | None = None) -> bool:
    """True if the licence server accepts TCP connections.

    ``host``/``port`` default to the configured licence server; they can be
    overridden so callers (and tests) can probe a specific endpoint.
    """
    host = LICENSE_HOST if host is None else host
    port = LICENSE_PORT if port is None else port
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False
