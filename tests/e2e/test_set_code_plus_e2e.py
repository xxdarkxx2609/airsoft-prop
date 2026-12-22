"""Full Set Code+ games, from the main menu to the result screen."""

from src.modes.set_code_plus import SetCodePlusMode
from tests.e2e.helpers import (
    assert_armed,
    assert_defused,
    assert_detonated,
    start_with_secret_code,
)
from tests.support.mock_driver import MockDriver

_CODE: str = "4711"


class TestSetCodePlusGame:
    """Guards the code-entry sub-screen together with the penalty detonation."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(SetCodePlusMode)
        start_with_secret_code(driver, _CODE)
        driver.plant_code_entry()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.type(_CODE)

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        # Three 10s penalties use up the 30s timer.
        wrong_digit = str((int(_CODE[0]) + 1) % 10)
        driver.type(wrong_digit * 3)

        # Well before the 30s timer: the penalties must be the trigger.
        assert_detonated(driver, timeout_sim=5)
