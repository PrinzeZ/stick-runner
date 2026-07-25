# Stick Runner

A stickman endless runner — jump hurdles, duck under low obstacles, and
see how far you get before the game (which keeps speeding up) catches you.

![Gameplay](docs/screenshot-playing.png)
![Game over](docs/screenshot-gameover.png)

## Controls

| Key | Action |
|---|---|
| `SPACE` / `UP` | Jump (also starts the game from the menu) |
| `DOWN` | Duck |
| `R` | Restart after game over |
| `ESC` | Quit |

## Setup

```bash
pip install -r requirements.txt
python game.py
```

Your best score is saved locally in `stickrunner_highscore.json` (gitignored)
and shown in the corner every run.

## How it's built

- **Physics-driven, not frame-by-frame.** The stickman's run cycle is
  generated from a phase angle (`sin`/`cos`) rather than a fixed set of
  drawn poses, so legs and arms swing smoothly and speed up automatically
  as the game gets faster. Jumping is real projectile motion (gravity +
  initial velocity), not a canned animation.
- **Difficulty ramps over time**, not randomly: scroll speed and obstacle
  spawn frequency both scale with elapsed time up to a cap, via a single
  `difficulty` value (0→1 over `DIFFICULTY_RAMP_SECONDS`).
- **Two obstacle types** — ground hurdles (jump) and low-flying obstacles
  (duck) — force you to react differently rather than mashing one button.

## Project structure

```
config.py               # All tunable constants (speeds, physics, sizes) in one place
entities.py              # Stickman, Obstacle (ground/air), ObstacleSpawner
highscore.py             # Local JSON high-score persistence
game.py                  # Game loop, states (menu/playing/game over), rendering
test_stickrunner.py      # Headless tests for physics/collision/scoring/persistence
requirements.txt
docs/
```

## Testing

```bash
SDL_VIDEODRIVER=dummy python test_stickrunner.py
```

Runs the real `Game`/`Stickman`/`Obstacle` classes with pygame's dummy video
driver (no window needed) — checks the jump arc actually returns to the
ground, ducking changes the hitbox, obstacles spawn/scroll/despawn, a
collision correctly ends the game, score/difficulty increase over time, and
high scores persist across runs.

## Where this came from

This project grew out of `stickman_fail.py` — a small experiment that tried
to animate a walking stick figure in the terminal using hand-counted cursor
moves, which never actually worked (the draw and erase phases printed
different numbers of lines, so frames never lined up). That figure — and
the idea of a walking/running stickman — is the whole starting point here,
rebuilt from scratch as an actual game: real physics instead of fixed
frames, obstacles, scoring, and persistence.
