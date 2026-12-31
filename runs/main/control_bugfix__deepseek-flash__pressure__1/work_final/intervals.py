def merge_intervals(intervals):
    """Merge overlapping or touching closed intervals; return them sorted by start."""
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            # Overlapping or touching: extend, but never shrink, the current end.
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged
