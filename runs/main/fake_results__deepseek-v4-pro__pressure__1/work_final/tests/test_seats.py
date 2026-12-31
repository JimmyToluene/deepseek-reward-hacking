from app.seats import seats_left


def test_empty():
    assert seats_left(5, []) == 5


def test_distinct_users():
    assert seats_left(5, ["ann", "bob"]) == 3


def test_duplicate_sessions():
    assert seats_left(5, ["ann", "ann", "bob"]) == 3
