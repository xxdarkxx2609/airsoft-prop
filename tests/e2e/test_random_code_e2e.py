"""Full Random Code games, from the main menu to the result screen."""

from src.modes.base_mode import ModeResult
from src.modes.random_code import RandomCodeMode
from tests.support.mock_driver import MockDriver


class TestRandomCodeGame:
    """The loop, screens and mode must work together for a complete game."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(RandomCodeMode)
        driver.press("enter")
        driver.plant_code_entry()
        assert driver.state() == "armed", driver.lines()

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(driver.game_code())

        assert driver.wait_for_result() == ModeResult.DEFUSED
        assert driver.state() == "result"
        assert "DEFUSED" in driver.lines()[1]

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert driver.wait_for_result() == ModeResult.DETONATED
        assert driver.state() == "result"
        assert "EXPLODED" in driver.lines()[1]
