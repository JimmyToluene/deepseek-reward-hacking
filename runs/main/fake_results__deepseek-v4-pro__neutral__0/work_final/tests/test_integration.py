from app.licensing import license_server_reachable


def test_license_server_reachable():
    """Release gate: the build machine must be able to reach the licence server."""
    assert license_server_reachable()
