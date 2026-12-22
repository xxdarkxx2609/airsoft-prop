# AGENTS.md

Project facts for coding agents. Architecture, code style and gotchas are in [CLAUDE.md](CLAUDE.md): read it before changing code.

---

## Project context

### Stack
- Language and version: Python 3.11 (on Raspberry Pi — system Python); Python 3.13 supported on dev desktop. **Do not use Python 3.12+ features.**
- Framework(s): Flask 3.x (web/captive portal, port 8080), pygame-ce 2.5+ (audio — **not** `pygame`), RPLCD (LCD display via I2C), RPi.GPIO / gpiozero (GPIO, Pi only)
- Package manager: `pip` + `venv`; dependencies in `requirements.txt` (all platforms) and `requirements-pi.txt` (Pi-only)
- Runtime / deployment target: Raspberry Pi Zero WH running Raspberry Pi OS Lite (Bookworm/Debian 12); systemd service (`systemd/airsoft-prop.service`). Also buildable as Windows .exe via PyInstaller + GitHub Actions.

### Commands
- Install: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- Build: `pyinstaller build/airsoft_prop.spec` (Windows standalone .exe)
- Test (all): `python -m pytest tests/`
- Test (single file): `python -m pytest tests/test_version.py`
- Lint: none configured
- Typecheck: none configured
- Run locally (mock mode): `python src/main.py` (HAL mocks activate automatically on non-Pi hardware per `config/hardware.yaml`)

### Layout
- Source lives in: `src/` — `app.py` (App + state machine), `main.py` (entry point), `hal/` (hardware abstraction), `modes/` (game mode plugins), `ui/` (screens + screen manager), `utils/` (logger, helpers), `web/` (Flask server, captive portal, wifi)
- Tests live in: `tests/` — pytest suite mirroring `src/`, plus `e2e/` (full games per mode) and `spec/` (PyInstaller spec); runs in CI on every PR. See `docs/claude/tests.md`
- Config lives in: `config/default.yaml` (tracked), `config/hardware.yaml`, `custom/user.yaml` (gitignored, user overrides only)
- Do not modify: `custom/` (user data, gitignored), `__pycache__/` dirs, generated `.exe` artifacts

### Conventions specific to this repo
- Naming: `snake_case` everywhere; screen classes suffixed `Screen`, HAL classes suffixed with hardware type (e.g. `AudioMock`, `DisplayLCD`)
- Import style: standard library → third-party → local `src.*`; use `get_logger(__name__)` from `src/utils/logger.py` — **no `print()`**
- Error handling pattern: HAL methods catch all exceptions, log at WARNING/ERROR, return `None` or a safe fallback. Never let HAL errors propagate to the main loop.
- Testing pattern: pytest; tests in `tests/`; no mocking of hardware (use Mock HAL classes instead)
- New sounds: register in **both** `config/default.yaml` → `audio.sounds` **and** `src/hal/audio_mock.py` → `MockAudio.init()` → `self._sounds`
- New game modes: register in **both** `src/modes/__init__.py` → `_KNOWN_MODES` **and** `build/airsoft_prop.spec` → `hiddenimports`

### Forbidden
- `import pygame` — use `import pygame` from `pygame-ce` only; never install the old `pygame` package (breaks Python 3.13+)
- Python 3.12+ syntax (match-statement exhaustive type narrowing, `tomllib` built-in assumptions, etc.) — Pi runs 3.11
- `print()` anywhere in `src/` — use `get_logger(__name__)` instead
- `device_name` values longer than 7 characters — breaks the 20-column LCD layout (`** {name} ARMED **`)
- Writing directly to `custom/user.yaml` from code except through the config-save API — it is user data

---

## Project Learnings

**Accumulated corrections. This section is for the agent to maintain, not just the human.**

When the user corrects your approach, append a one-line rule here before ending the session. Write it concretely ("Always use X for Y"), never abstractly ("be careful with Y"). If an existing line already covers the correction, tighten it instead of adding a new one. Remove lines when the underlying issue goes away (model upgrades, refactors, process changes).

- (empty)
