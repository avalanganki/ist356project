# tests/test_delay.py: unit tests for code/delay.py (threshold, boundary, empty list).
# Folder name "code" shadows Python's stdlib module, so import by file name with code/ on the path.
from delay import LATE_THRESHOLD_MINUTES, is_late, late_rate


def test_threshold_is_five_minutes():
    assert LATE_THRESHOLD_MINUTES == 5


def test_is_late_boundary():
    assert is_late(5) is True
    assert is_late(4.9) is False


def test_early_trips_are_not_late():
    assert is_late(-3) is False


def test_late_rate_mixed():
    assert late_rate([0, 2, 5, 7, -1]) == 0.4


def test_late_rate_empty():
    assert late_rate([]) == 0.0