"""A definition of a delay"""

LATE_THRESHOLD_MINUTES = 5


def is_late(delay_minutes: float) -> bool:
    """Return True when a trip is at least the late threshold behind schedule."""
    return delay_minutes >= LATE_THRESHOLD_MINUTES


def late_rate(delays: list[float]) -> float:
    """Return the share of trips that are late. Returns 0.0 for an empty list."""
    if not delays:
        return 0.0
    late = sum(1 for d in delays if is_late(d))
    return late / len(delays)


if __name__ == "__main__":
    sample = [0, 2, 5, 7, -1]
    print(f"Late rate: {late_rate(sample):.0%}")