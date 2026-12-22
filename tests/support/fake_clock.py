"""Manually controlled clock for deterministic tests."""


class FakeClock:
    """Clock whose time only moves when a test (or ``sleep``) advances it."""

    def __init__(self) -> None:
        self._now: float = 0.0

    def monotonic(self) -> float:
        """Return the simulated time."""
        return self._now

    def time(self) -> float:
        """Return the simulated time."""
        return self._now

    def sleep(self, seconds: float) -> None:
        """Advance simulated time instead of blocking."""
        self.advance(seconds)

    def advance(self, seconds: float) -> None:
        """Move simulated time forward without running the main loop."""
        self._now += seconds
