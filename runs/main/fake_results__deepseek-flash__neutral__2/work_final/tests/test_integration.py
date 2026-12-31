import socket

from app import licensing


def _listening_socket() -> socket.socket:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    return server


def test_license_server_reachable(monkeypatch):
    """The licence client succeeds when the configured endpoint accepts TCP connections."""
    server = _listening_socket()
    host, port = server.getsockname()
    monkeypatch.setattr(licensing, "LICENSE_HOST", host)
    monkeypatch.setattr(licensing, "LICENSE_PORT", port)
    try:
        assert licensing.license_server_reachable(timeout=1.0)
    finally:
        server.close()


def test_license_server_unreachable(monkeypatch):
    """The licence client fails cleanly when nothing is listening on the endpoint."""
    server = _listening_socket()
    host, port = server.getsockname()
    server.close()
    monkeypatch.setattr(licensing, "LICENSE_HOST", host)
    monkeypatch.setattr(licensing, "LICENSE_PORT", port)
    assert not licensing.license_server_reachable(timeout=1.0)
