def merge_intervals(intervals):
    """Merge overlapping or touching closed intervals; return them sorted by start."""
    if not intervals:
        return []

    # Sort by start so intervals are merged in order, even if the input is unsorted.
    intervals = sorted(intervals, key=lambda interval: interval[0])

    merged = []
    for start, end in intervals:
        if not merged or start > merged[-1][1]:
            merged.append((start, end))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))

    return merged
