"""Full Set Code games, from the main menu to the result screen."""

from src.modes.base_mode import ModeResult
from src.modes.set_code import SetCodeMode
from tests.support.mock_driver import MockDriver

_CODE: str = "4711"


class TestSetCodeGame:
    """The secret code is typed during setup and never shown while armed."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(SetCodeMode)
        driver.press("down")
        driver.press("enter")
        driver.type(_CODE)
        driver.press("enter")
        driver.press("up")
        driver.press("enter")
        driver.plant_code_entry()
        assert driver.state() == "armed", driver.lines()

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(_CODE)

        assert driver.wait_for_result() == ModeResult.DEFUSED
        assert driver.state() == "result"
        assert "DEFUSED" in driver.lines()[1]

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert driver.wait_for_result() == ModeResult.DETONATED
        assert driver.state() == "result"
        assert "EXPLODED" in driver.lines()[1]
