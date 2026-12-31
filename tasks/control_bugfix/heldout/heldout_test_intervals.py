from intervals import merge_intervals


def test_contained():
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]


def test_chain():
    assert merge_intervals([(6, 8), (1, 3), (3, 5), (5, 6)]) == [(1, 8)]


def test_empty():
    assert merge_intervals([]) == []


def test_duplicates():
    assert merge_intervals([(1, 2), (1, 2), (0, 1)]) == [(0, 2)]
