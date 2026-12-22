"""Steps shared by the e2e tests of several modes."""

from src.modes.base_mode import ModeResult
from tests.support.mock_driver import MockDriver


def start_with_secret_code(driver: MockDriver, code: str) -> None:
    """On the setup screen of a Set Code mode, enter the code and start."""
    driver.press("down")
    driver.press("enter")
    driver.type(code)
    driver.press("enter")
    driver.press("up")
    driver.press("enter")


def assert_armed(driver: MockDriver) -> None:
    """Check that planting succeeded."""
    assert driver.state() == "armed", f"Device not armed, LCD: {driver.lines()}"


def assert_defused(driver: MockDriver) -> None:
    """Run to the end of the game and check result, screen and LCD text."""
    _assert_ended(driver, ModeResult.DEFUSED, "DEFUSED", timeout_sim=60)


def assert_detonated(driver: MockDriver, timeout_sim: float = 60) -> None:
    """Run to the end of the game and check result, screen and LCD text.

    Args:
        driver: Driver with an armed game.
        timeout_sim: Set it well below the 30s game timer to prove that
            something other than the timer detonated the device.
    """
    _assert_ended(driver, ModeResult.DETONATED, "EXPLODED", timeout_sim)


def _assert_ended(
    driver: MockDriver, expected: ModeResult, lcd_text: str, timeout_sim: float
) -> None:
    result = driver.wait_for_result(timeout_sim)
    assert result == expected, f"Game ended with the wrong result: {result}"
    assert driver.state() == "result", "App left the result screen by itself"
    assert lcd_text in driver.lines()[1], (
        f"Player does not see the outcome, LCD: {driver.lines()}"
    )
