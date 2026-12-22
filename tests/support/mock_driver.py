"""Headless driver that plays the real App like a player would.

Feeds key presses, reads the four LCD lines as text and controls time.
No pygame window, no stdin reader thread, no real waiting::

    with MockDriver() as driver:
        driver.select_mode(RandomCodeMode)
        driver.press("enter")          # start with the default setup
        driver.plant_code_entry()
        driver.type(driver.game_code())
        assert driver.wait_for_result() == ModeResult.DEFUSED
"""

from __future__ import annotations

import queue
import shutil
import tempfile
from pathlib import Path
from types import TracebackType
from unittest import mock

from src import modes as modes_module
from src.app import App
from src.hal.audio_mock import MockAudio
from src.hal.battery_none import NoBattery
from src.hal.display_mock import MockDisplay
from src.hal.input_mock import MockInput
from src.hal.led_mock import MockLed
from src.hal.usb_detector_mock import MockUsbDetector
from src.hal.wires_mock import MockWires
from src.modes.base_mode import BaseMode, GameContext, ModeResult
from src.ui.lcd_helpers import register_custom_chars
from src.ui.planting_screen import PlantingScreen
from src.utils import config as config_module
from tests.support.fake_clock import FakeClock

_REPO_CONFIG_DIR: Path = Path(__file__).resolve().parents[2] / "config"

# Upper bound for plant_timed(): 20 simulated seconds at 5 fps.
_MAX_PLANT_STEPS: int = 100


class MockDriver:
    """Context manager around a running mock App; starts in the main menu.

    The App reads ``default.yaml`` with ``test.yaml`` on top from a temp
    directory, so the developer's own ``custom/`` is neither read nor
    written.
    """

    def __enter__(self) -> MockDriver:
        """Start the App on mock HALs and skip the boot screen."""
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        (root / "config").mkdir()
        (root / "custom").mkdir()
        shutil.copy(_REPO_CONFIG_DIR / "default.yaml", root / "config")
        shutil.copy(_REPO_CONFIG_DIR / "test.yaml", root / "custom" / "user.yaml")
        self._path_patches = [
            mock.patch.multiple(
                config_module,
                _PROJECT_ROOT=root,
                _CONFIG_DIR=root / "config",
                _CUSTOM_DIR=root / "custom",
            ),
            # Keeps the developer's custom/modes/ out of mode discovery.
            mock.patch.object(modes_module, "get_project_root", lambda: root),
        ]
        for patch in self._path_patches:
            patch.start()
        try:
            self._start_app()
        except BaseException:
            self._cleanup()
            raise
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Shut the App down and restore the project paths."""
        try:
            self._app.shutdown()
        finally:
            self._cleanup()

    def _start_app(self) -> None:
        self._clock = FakeClock()
        self._keys: queue.Queue[str] = queue.Queue()
        self._display = MockDisplay()
        self._wires = MockWires()
        self._usb = MockUsbDetector()

        # HALs are attached directly: App.init() would open a pygame window
        # and start the stdin reader, web server and network threads.
        app = App(mock=True, clock=self._clock)
        app.display = self._display
        app.input = MockInput(external_key_queue=self._keys)
        app.wires = self._wires
        app.usb_detector = self._usb
        app.audio = MockAudio()
        app.battery = NoBattery()
        app.led = MockLed()
        app._init_modes()
        app._init_screens()
        register_custom_chars(app.display)
        self._app = app

        app.screen_manager.switch_to("boot")
        self.press("enter")

    def _cleanup(self) -> None:
        for patch in self._path_patches:
            patch.stop()
        self._tmp.cleanup()

    # -- actions --------------------------------------------------------------

    def press(self, key: str) -> None:
        """Press one key (e.g. ``"enter"``, ``"down"``, ``"5"``) and run a frame."""
        self._keys.put(key)
        self.step()

    def type(self, digits: str) -> None:
        """Press a sequence of digit keys, one frame each."""
        for digit in digits:
            self.press(digit)

    def step(self, n: int = 1) -> None:
        """Run ``n`` main-loop frames (0.2 simulated seconds each).

        Raises:
            RuntimeError: If a frame failed. The App only logs such errors.
        """
        for _ in range(n):
            self._app.step()
            if self._app._consecutive_errors:
                raise RuntimeError("Main-loop frame failed, see captured log")

    def advance(self, seconds: float) -> None:
        """Jump forward in time; the App notices on the next ``step()``."""
        self._clock.advance(seconds)

    def wait_for_result(self, timeout_sim: float = 60) -> ModeResult:
        """Step until the game has ended and return its result.

        Args:
            timeout_sim: Give up after this many simulated seconds.

        Raises:
            TimeoutError: If the game is still running after ``timeout_sim``.
        """
        deadline = self._clock.monotonic() + timeout_sim
        while self.state() != "result":
            if self._clock.monotonic() >= deadline:
                raise TimeoutError(
                    f"No result after {timeout_sim}s simulated time, "
                    f"screen={self.state()!r}, lines={self.lines()}"
                )
            self.step()
        self.step()  # The transition may happen mid-frame; draw the result.
        result = self.result()
        assert result is not None, "Result screen active without a game result"
        return result

    # -- readback -------------------------------------------------------------

    def lines(self) -> list[str]:
        """Return the four LCD lines, 20 characters each."""
        return self._display.get_lines()

    def state(self) -> str:
        """Return the active screen name, e.g. ``"menu"`` or ``"armed"``."""
        return self._app.screen_manager.active_name

    def result(self) -> ModeResult | None:
        """Return the result of the last game, or None before the first one ends."""
        return self._app.game_result

    # -- menu and planting ----------------------------------------------------

    def select_mode(self, cls: type[BaseMode]) -> None:
        """Move the menu cursor from the top to a mode and open its setup."""
        index = [type(m) for m in self._app.modes].index(cls)
        for _ in range(index):
            self.press("down")
        self.press("enter")

    def plant_code_entry(self) -> None:
        """Plant a CODE_ENTRY mode by typing the displayed activation code."""
        self.type(self.planting_code())

    def plant_timed(self) -> None:
        """Plant a TIMED mode by holding Enter until the device is armed."""
        for _ in range(_MAX_PLANT_STEPS):
            if self.state() != "planting":
                return
            self.press("enter")
        raise TimeoutError(f"Planting did not complete, lines={self.lines()}")

    # -- game internals -------------------------------------------------------

    def game_code(self) -> str:
        """Return the code that defuses the current code-based game."""
        return self._context().custom_data["code"]

    def planting_code(self) -> str:
        """Return the activation code shown on the planting screen."""
        screen = self._app.screen_manager.get_screen("planting")
        assert isinstance(screen, PlantingScreen)
        return screen.activation_code

    def wire_role(self, name: str) -> str:
        """Return a wire's role: ``"defuse"``, ``"detonate"`` or ``"penalty"``."""
        return self._context().wire_roles[name]

    def defuse_wire(self) -> str:
        """Return the name of the wire that defuses the device."""
        return self._wire_with_role("defuse")

    def detonate_wire(self) -> str:
        """Return the name of the wire that detonates the device."""
        return self._wire_with_role("detonate")

    def _wire_with_role(self, role: str) -> str:
        return next(n for n in self._context().wire_roles if self.wire_role(n) == role)

    def _context(self) -> GameContext:
        context = self._app.game_context
        assert context is not None, "No game started yet"
        return context

    # -- direct access for special cases --------------------------------------

    @property
    def app(self) -> App:
        """The running App."""
        return self._app

    @property
    def wires(self) -> MockWires:
        """The simulated wires, e.g. ``driver.wires.cut_wire("Red")``."""
        return self._wires

    @property
    def usb(self) -> MockUsbDetector:
        """The simulated USB detector, e.g. ``driver.usb.toggle()``."""
        return self._usb
