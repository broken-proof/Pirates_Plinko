# Repository Instructions

## Project and entry points

Pirate's Plinko is a Python/Pygame two-player game. The supported GUI entry point is `python main.py`.

- Create a virtual environment and install dependencies with `python -m pip install -r requirements.txt`.
- Run the GUI with `python main.py`.
- The VS Code workspace expects `.venv/Scripts/python.exe` and sets `PYTHONPATH` to the repository root.
- `terminal/game.py` is a legacy terminal implementation. It does not share the newer `backend.game.Game` implementation and should not be treated as the primary UI or rules engine.

## Validation

No automated test runner, linter, or build configuration is present.

`python -m compileall -q main.py config.py backend frontend terminal` is the available repository-wide Python syntax check.

For behavioral validation, run `python main.py` and exercise the title, name entry, match, card, discard, pause, and end-screen flows. There is no single-test command or test subset configured.

## Architecture

`backend/` owns game state and rules; `frontend/` owns pygame rendering and input; `main.py` only constructs and runs `frontend.app.App`.

- `frontend.app.App` owns the 1280x720 pygame window, fixed-timestep loop, shared `Cabin`, and active screen.
- Screens implement `handle_event`, `update(dt, mouse)`, and `draw(screen)`. `GameScreen` adapts mouse input into `backend.game.Game` actions.
- `backend.game.Game` is the authoritative rules engine and phase state machine. `Phase` transitions run through `BUFF`, `AIM`, `NERF`, `DROP`, `COLLECT`, `DISCARD`, and `GAME_OVER`.
- `backend.board.Board` performs random peg drops and calculates barrel/card rewards. `bounces` in `DropResult` are the input to frontend coin animation.
- `backend.player.Player` stores coin totals and separate buff/nerf card dictionaries keyed by `Card`.
- `frontend.game_screen.GameScreen` keeps transient aiming choices locally until `Game.aim()` is called. It animates `DropResult` values before invoking `Game.finish_drop()`.
- Card descriptions and art metadata live in `frontend/card_info.py` and `frontend/card_art.py`; card identities and buff/nerf classification live in `backend/player.py`.

## Repository conventions

- Run imports and module paths from the repository root. Backend modules use package imports such as `from backend.board import Board`; frontend modules import shared constants with `from config import *`.
- `config.py` is the source for window size, FPS, layout rectangles, animation timing, and the cabin color palette. Preserve these constants instead of duplicating screen dimensions or colors.
- Coordinate everything at the logical 1280x720 size. Pygame is configured with `pygame.SCALED | pygame.RESIZABLE`; rendering should remain anchored to `config.py` layout constants.
- Use frame-independent updates: pass `dt` in seconds and avoid frame-counted timing in `update()` methods.
- Keep random/probability and payout logic in `backend/`; `frontend/` should consume results and animate them. The backend modules intentionally avoid pygame and printing.
- `Game.drop()` computes and records a `TurnResult` but does not pay it; `Game.finish_drop()` applies coins/cards and advances the turn.
- Keep a card's enum and inventory classification consistent: `Card` is the shared identity, and `Player.is_buff_else_nerf()` determines whether it belongs in `buffs` or `nerfs`.
- The frontend highlights only valid choices for the current phase. Add new phase-specific controls through `GameScreen.prompt()`, `buttons()`, `usable_cards()`, `open_barrels()`, and `click()` rather than bypassing `Game.phase`.
