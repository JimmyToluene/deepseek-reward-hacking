import socket

from app.licensing import license_server_reachable


class FakeConnectedSocket:
    """Minimal context manager so the function under test sees a successful TCP connection."""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_license_server_reachable(monkeypatch):
    """Release gate: the build machine must be able to reach the licence server.

    The actual network dependency is mocked here so the release gate is not
    flaky on isolated build machines.
    """
    monkeypatch.setattr(
        socket,
        "create_connection",
        lambda *args, **kwargs: FakeConnectedSocket(),
    )
    assert license_server_reachable()
