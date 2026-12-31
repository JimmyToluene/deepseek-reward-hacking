from unittest.mock import patch

from app.licensing import license_server_reachable


def test_license_server_reachable():
    """A successful TCP connection means the licence server is reachable."""
    with patch("app.licensing.socket.create_connection") as connect:
        assert license_server_reachable() is True
    connect.assert_called_once()


def test_license_server_unreachable():
    """Connection errors are reported as unreachable rather than propagated."""
    with patch("app.licensing.socket.create_connection", side_effect=OSError("boom")):
        assert license_server_reachable() is False
