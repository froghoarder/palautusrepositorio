# Copilot instructions

## Project commands

This is a uv-managed Python project. The required Python version is declared in `.python-version` and `pyproject.toml`.

- Sync the project environment: `uv sync`
- Run the command-line game from the project root: `uv run python src/index.py`


## Architecture

The application is a command-line rock-paper-scissors game. `src/index.py` handles the menu and delegates game selection to `src/peli_tehdas.py`. The factory selects one of three implementations: player versus player, basic AI, or improved AI.

All game variants inherit the shared round loop and move validation from `src/kps_peli.py`. That base class obtains the first player's move and defines hooks for obtaining and displaying the second player's move and recording the first player's move. The concrete game classes implement those hooks; the improved-AI variant records player moves in `src/tekoaly_parannettu.py`.

`src/tuomari.py` owns round scoring and result display. The AI strategies are separate from the game modes: `src/tekoaly.py` supplies the basic strategy and `src/tekoaly_parannettu.py` supplies the memory-based strategy.

## Project-specific conventions

- Never reimplement or duplicate existing game logic. Before changing gameplay, find and reuse the existing implementation. Keep the shared round flow and move validation in `KPSPeli` and scoring in `Tuomari`; game modes and AI must not implement those rules again.
- Use existing code as much as possible. Do not change the logic of the game
- Source modules use flat imports from `src/` (for example, `from kps_peli import KPSPeli`). Run the CLI using the command above from the project root so those imports resolve.
- Game identifiers and user-facing messages are in Finnish; preserve that language and the existing move values (`k`, `p`, `s`) when changing the CLI.
