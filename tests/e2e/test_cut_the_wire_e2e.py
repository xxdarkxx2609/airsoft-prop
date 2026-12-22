"""Full Cut the Wire games, from the main menu to the result screen."""

from src.modes.cut_the_wire import CutTheWireMode
from tests.e2e.helpers import assert_armed, assert_defused, assert_detonated
from tests.support.mock_driver import MockDriver


class TestCutTheWireGame:
    """Guards wire polling in the loop. Roles are random, so tests look them up."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(CutTheWireMode)
        driver.press("enter")
        driver.plant_timed()
        assert_armed(driver)

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.wires.cut_wire(driver.defuse_wire())

        assert_defused(driver)

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.wires.cut_wire(driver.detonate_wire())

        # Well before the 30s timer: the wire must be the trigger.
        assert_detonated(driver, timeout_sim=5)
