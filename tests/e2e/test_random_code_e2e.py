"""Full Random Code games, from the main menu to the result screen."""

from src.modes.random_code import RandomCodeMode
from tests.e2e.helpers import assert_armed, assert_defused, assert_detonated
from tests.support.mock_driver import MockDriver


class TestRandomCodeGame:
    """Guards the hand-over from setup to planting, where the game code is reused."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(RandomCodeMode)
        driver.press("enter")
        driver.plant_code_entry()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(driver.game_code())

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert_detonated(driver)
