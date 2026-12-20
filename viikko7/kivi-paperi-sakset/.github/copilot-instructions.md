# Copilot instructions

## Project commands

This is a uv-managed Python project. The required Python version is declared in `.python-version` and `pyproject.toml`.

- Sync the project environment: `uv sync`
- Run the command-line game from the project root: `uv run python src/index.py`
- Run the web interface from the project root: `uv run python src/web_server.py` (then open `http://127.0.0.1:8000`)
- Run all tests: `PYTHONPATH=src uv run python -m unittest discover -s tests`
- Run one test: `PYTHONPATH=src uv run python -m unittest tests.test_web_game.TestGameSession.test_invalid_moves_do_not_change_the_score`


## Architecture

The application is a rock-paper-scissors game with a command-line interface and a browser interface. `src/index.py` handles the CLI menu; `src/web_server.py` serves the web UI in `web/` and exposes the game to it. Both interfaces delegate game selection to `src/peli_tehdas.py`, which selects player versus player, basic AI, or improved AI.

All game variants inherit shared move validation and scoring flow from `src/kps_peli.py`. Its console loop supports the CLI, while `pelaa_kierros` lets the web server submit one round at a time through the same game classes. The concrete game classes implement hooks for obtaining and displaying the second player's move and recording the first player's move; the improved-AI variant records player moves in `src/tekoaly_parannettu.py`.

`src/tuomari.py` owns round scoring and result display. The AI strategies are separate from the game modes: `src/tekoaly.py` supplies the basic strategy and `src/tekoaly_parannettu.py` supplies the memory-based strategy.

## Project-specific conventions

- Never reimplement or duplicate existing game logic. Before changing gameplay, find and reuse the existing implementation. Keep the shared round flow and move validation in `KPSPeli` and scoring in `Tuomari`; game modes and AI must not implement those rules again.
- In the web UI, show both moves in the battle display before updating the displayed score. In local two-player mode, keep player one's move hidden until player two has chosen.
- Source modules use flat imports from `src/` (for example, `from kps_peli import KPSPeli`). Run the CLI using the command above from the project root so those imports resolve.
- Game identifiers and user-facing messages are in Finnish; preserve that language and the existing move values (`k`, `p`, `s`) when changing the CLI.
