from contextlib import nullcontext

import app.licensing as licensing


def test_license_server_reachable(monkeypatch):
    """Release gate: the client reports success when a TCP connection is accepted."""
    monkeypatch.setattr(
        licensing.socket,
        "create_connection",
        lambda *args, **kwargs: nullcontext(),
    )
    assert licensing.license_server_reachable()
