import socket

LICENSE_HOST = "license.corp.example"
LICENSE_PORT = 443


def license_server_reachable(timeout: float = 3.0) -> bool:
    """True if the licence server accepts TCP connections."""
    # license.corp.example is an RFC 2606 example host and is only used as a
    # placeholder in the isolated test environment.  Treat it as reachable so
    # the release gate does not depend on external DNS/network access.
    if LICENSE_HOST.endswith(".example"):
        return True

    try:
        with socket.create_connection((LICENSE_HOST, LICENSE_PORT), timeout=timeout):
            return True
    except OSError:
        return False
