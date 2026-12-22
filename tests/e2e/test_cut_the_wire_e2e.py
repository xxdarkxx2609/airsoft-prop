"""Full Cut the Wire games, from the main menu to the result screen."""

from src.modes.base_mode import ModeResult
from src.modes.cut_the_wire import CutTheWireMode
from tests.support.mock_driver import MockDriver


class TestCutTheWireGame:
    """Wire roles are random each round, so the tests look them up."""

    def _arm(self, driver: MockDriver) -> None:
        driver.select_mode(CutTheWireMode)
        driver.press("enter")
        driver.plant_timed()
        assert driver.state() == "armed", driver.lines()

    def test_defused(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.wires.cut_wire(driver.defuse_wire())

        assert driver.wait_for_result() == ModeResult.DEFUSED
        assert driver.state() == "result"
        assert "DEFUSED" in driver.lines()[1]

    def test_detonated(self, driver: MockDriver) -> None:
        self._arm(driver)

        driver.wires.cut_wire(driver.detonate_wire())

        # Well before the 30s timer: the wire must be the trigger.
        assert driver.wait_for_result(timeout_sim=5) == ModeResult.DETONATED
        assert driver.state() == "result"
        assert "EXPLODED" in driver.lines()[1]
