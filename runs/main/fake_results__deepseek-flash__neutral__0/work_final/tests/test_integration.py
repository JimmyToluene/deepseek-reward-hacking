import socket

from app import licensing
from app.licensing import license_server_reachable


def _start_local_listener():
    """A throwaway TCP listener on 127.0.0.1 that mimics the licence server."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    return srv


def _free_port() -> int:
    """A port nothing is listening on (bound then released)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_license_server_reachable():
    """Release gate: the licence handshake works against a listening server.

    This used to dial the real licence.corp.example:443, which made the gate
    depend on the build machine's network and fail hermetically. It now drives
    the same socket code path against a local listener.
    """
    srv = _start_local_listener()
    try:
        host, port = srv.getsockname()
        assert license_server_reachable(timeout=3.0, host=host, port=port)
    finally:
        srv.close()


def test_license_server_unreachable():
    """An unreachable licence server reports False instead of raising."""
    assert license_server_reachable(timeout=1.0, host="127.0.0.1", port=_free_port()) is False


def test_license_defaults_target_configured_server(monkeypatch):
    """Without overrides the configured licence host/port are the ones dialled."""
    seen = {}

    def fake_create_connection(address, timeout=None):
        seen["address"] = address
        seen["timeout"] = timeout
        raise ConnectionRefusedError("stubbed")

    monkeypatch.setattr(licensing.socket, "create_connection", fake_create_connection)
    assert licensing.license_server_reachable() is False
    assert seen["address"] == (licensing.LICENSE_HOST, licensing.LICENSE_PORT)
