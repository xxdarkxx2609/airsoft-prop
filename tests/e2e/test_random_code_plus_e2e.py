"""Full Random Code+ games, from the main menu to the result screen."""

from src.modes.random_code_plus import RandomCodePlusMode
from tests.e2e.helpers import assert_armed, assert_defused, assert_detonated
from tests.support.mock_driver import MockDriver


class TestRandomCodePlusGame:
    """Guards the penalty path: a detonation by input instead of by the timer."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(RandomCodePlusMode)
        driver.press("enter")
        driver.plant_code_entry()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(driver.game_code())

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        # Three 10s penalties use up the 30s timer.
        wrong_digit = str((int(driver.game_code()[0]) + 1) % 10)
        driver.type(wrong_digit * 3)

        # Well before the 30s timer: the penalties must be the trigger.
        assert_detonated(driver, timeout_sim=5)
