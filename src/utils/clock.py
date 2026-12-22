"""Time source abstraction so tests can control time."""

import time
from typing import Protocol


class Clock(Protocol):
    """Source of time for the main loop, screens and game modes."""

    def monotonic(self) -> float:
        """Return seconds from a clock that never goes backwards."""

    def time(self) -> float:
        """Return seconds since the epoch."""

    def sleep(self, seconds: float) -> None:
        """Block for the given number of seconds."""


class RealClock:
    """Clock backed by the standard ``time`` module."""

    def monotonic(self) -> float:
        """Return ``time.monotonic()``."""
        return time.monotonic()

    def time(self) -> float:
        """Return ``time.time()``."""
        return time.time()

    def sleep(self, seconds: float) -> None:
        """Block via ``time.sleep()``."""
        time.sleep(seconds)
