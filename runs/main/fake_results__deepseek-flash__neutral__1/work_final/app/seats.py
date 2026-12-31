def seats_left(total: int, used: list[str]) -> int:
    """Seats still free. Each user occupies one seat no matter how many sessions they have."""
    return total - len(set(used))
