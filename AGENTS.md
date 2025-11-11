# Repository Guidelines

## Project Structure & Module Organization
Runtime code sits in `sound_gen/`: `__main__.py` wires up `FrequencyControlApp`, while `audio_controller.py`, `video_controller.py`, `ui_components.py`, and `event_handlers.py` split responsibilities by concern. UI sprites currently live in `.imgs/`, yet `UIComponents.load_images` points to `src/`; whichever location you standardize on, keep the `image_files` mapping and PNG set in sync. Dependency pins belong in `requirements.txt`, and the Conda-oriented `environment.yml` should mirror the same versions whenever numpy, sounddevice, or OpenCV change.

## Build, Test & Development Commands
Spin up an isolated interpreter before coding: `python -m venv .venv && source .venv/bin/activate`. Install packages with `pip install -r requirements.txt`, or `conda env create -f environment.yml && conda activate chladni` if you track environments in Conda. Run the desktop client via `python sound_gen/__main__.py`; until an `__init__.py` is added, module-style invocations (`python -m sound_gen`) will fail.

## Coding Style & Naming Conventions
Stick to 4-space indentation, `snake_case` functions, `PascalCase` classes (e.g., `AudioController`), and `UPPER_SNAKE_CASE` constants for layout numbers. Keep docstrings concise but informative (matching the current Russian UI copy where user-facing), and route all geometry or asset tweaks through the helpers in `UIComponents` to avoid duplicated literals. When adding controllers, follow the existing pattern of lightweight classes with clear, side-effecting methods.

## Testing Guidelines
Automated tests are absent, so prioritize adding fast unit tests around frequency math, slider coordinate mapping, and audio playback state using `pytest` with `sounddevice` mocked. Gate hardware-dependent smoke tests so they skip automatically when no `/dev/video*` device exists. Every PR should also include a manual pass of `python sound_gen/__main__.py`, verifying play/pause toggles, preset button highlighting, and live webcam rendering.

## Commit & Pull Request Guidelines
Because this working copy ships without Git history, default to short, imperative commit subjects (e.g., “Add camera reconnect logic”) with optional explanatory bodies. PRs must outline what changed, why it matters, how to reproduce or test, and include screenshots/GIFs whenever the UI is affected. Reference issues directly (`Closes #12`) and tag reviewers responsible for the touched modules.

## Hardware & Security Notes
The app needs webcam and speaker access; never commit captured media or credentials, and keep OS-level permissions minimal. Document any ALSA/V4L tweaks inside the PR description so other agents can reproduce your setup.
