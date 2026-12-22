"""Full USB Key Cracker games, from the main menu to the result screen."""

from src.modes.base_mode import ModeResult
from src.modes.usb_key_cracker import UsbKeyCrackerMode
from tests.support.mock_driver import MockDriver


class TestUsbKeyCrackerGame:
    """Cracking runs on ticks and elapsed time, not on key presses."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(UsbKeyCrackerMode)
        driver.press("enter")
        driver.plant_timed()
        assert driver.state() == "armed", driver.lines()

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.usb.set_valid_defuse_token("e2e-token")
        driver.usb.toggle()

        assert driver.wait_for_result() == ModeResult.DEFUSED
        assert driver.state() == "result"
        assert "DEFUSED" in driver.lines()[1]

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.advance(31.0)

        assert driver.wait_for_result() == ModeResult.DETONATED
        assert driver.state() == "result"
        assert "EXPLODED" in driver.lines()[1]
