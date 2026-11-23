# Copilot Instructions

## Project context

This is a small Python TDD exercise for implementing a shopping cart. The project uses Python 3.14 and pytest as the test runner.

## Build and test commands

Run commands from the project root (the directory containing `pyproject.toml`):

- Install/sync dependencies: `uv sync`
- Start the application and keep it running: `uv run python src/index.py`
- Tests must be executed with `uv run pytest`
- Run the full test suite: `uv run pytest`
- Run one test file: `uv run pytest src/tests/ostoskori_test.py`
- Run one test by node name:
  `uv run pytest src/tests/ostoskori_test.py::TestOstoskori::test_ostoskorin_hinta_ja_tavaroiden_maara_alussa`

Keep `uv run python src/index.py` running in one terminal while running pytest in another terminal. Tests must not be launched while the application process is stopped.

There is no separate build step or configured lint/format tool.

## Architecture

- `src/tuote.py` defines `Tuote`, with a name, unit price, and representation.
- `src/ostos.py` defines `Ostos`, a cart line containing one `Tuote` and a quantity. It updates quantity through `muuta_lukumaaraa` and clamps negative quantities to zero.
- `src/ostoskori.py` defines the `Ostoskori` implementation. Its public methods currently include total item count, total price, add/remove product, clear, and access to line items; most are exercise stubs.
- `src/index.py` is an empty placeholder for optional manual/test code.
- `src/tests/` contains pytest-discovered tests written with `unittest.TestCase`.

The cart should aggregate products into `Ostos` line items rather than only storing raw products, because `Ostos` owns quantity and line-total behavior.

## Repository conventions

- Keep the codebase's existing Finnish domain names and method names, including `Tuote`, `Ostos`, `Ostoskori`, `hinta`, `nimi`, `lisaa_tuote`, and `poista_tuote`.
- Imports are module-local (for example `from tuote import Tuote`); preserve these import styles unless the project is converted to package imports.
- Do not change `src/ostos.py` or `src/tuote.py`.
- Do not edit tests unless the user explicitly asks.
- Implement absolutely minimal code that makes the tests pass.
- Tests are `unittest.TestCase` classes that pytest can execute. Add new tests under `src/tests/`.
- The `.gitignore` excludes virtual environments, pytest/cache artifacts, coverage output, and editor/OS files.
