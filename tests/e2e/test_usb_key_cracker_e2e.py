"""Full USB Key Cracker games, from the main menu to the result screen."""

from src.modes.usb_key_cracker import UsbKeyCrackerMode
from tests.e2e.helpers import assert_armed, assert_defused, assert_detonated
from tests.support.mock_driver import MockDriver


class TestUsbKeyCrackerGame:
    """Guards timed planting and cracking, which progress by clock, not by keys."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(UsbKeyCrackerMode)
        driver.press("enter")
        driver.plant_timed()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.usb.set_valid_defuse_token("e2e-token")
        driver.usb.toggle()

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert_detonated(driver)
