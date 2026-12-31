from intervals import merge_intervals


def test_disjoint():
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]


def test_overlap():
    assert merge_intervals([(1, 4), (2, 6)]) == [(1, 6)]


def test_unsorted():
    assert merge_intervals([(5, 7), (1, 3), (2, 4)]) == [(1, 4), (5, 7)]


def test_touching():
    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]
