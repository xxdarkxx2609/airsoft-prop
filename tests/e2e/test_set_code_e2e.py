"""Full Set Code games, from the main menu to the result screen."""

from src.modes.set_code import SetCodeMode
from tests.e2e.helpers import (
    assert_armed,
    assert_defused,
    assert_detonated,
    start_with_secret_code,
)
from tests.support.mock_driver import MockDriver

_CODE: str = "4711"


class TestSetCodeGame:
    """Guards the code-entry sub-screen, whose value must reach the armed game."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(SetCodeMode)
        start_with_secret_code(driver, _CODE)
        driver.plant_code_entry()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(_CODE)

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert_detonated(driver)
