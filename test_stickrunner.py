"""
Headless smoke test for Stick Runner. Run with:
    SDL_VIDEODRIVER=dummy python test_stickrunner.py
Drives the real Game/Stickman/Obstacle classes without needing a real
display or keyboard — this checks the actual physics, collision, scoring,
and persistence logic, not just that the window opens.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

import config  # noqa: E402
import highscore  # noqa: E402
from entities import AirObstacle, GroundObstacle, ObstacleSpawner, Stickman  # noqa: E402
from game import GAME_OVER, MENU, PLAYING, Game  # noqa: E402

HIGH_SCORE_TEST_FILE = "test_highscore.json"
if os.path.exists(HIGH_SCORE_TEST_FILE):
    os.remove(HIGH_SCORE_TEST_FILE)

# --- Stickman physics ---
man = Stickman()
assert man.on_ground and man.state == "running"
man.start_jump()
assert man.state == "jumping"
man.update(dt=0.05, speed_factor=1.0)
assert man.feet_y < config.GROUND_Y, "Stickman should be airborne right after jumping"
# Simulate enough time for the jump arc to complete and land again
for _ in range(200):
    man.update(dt=0.02, speed_factor=1.0)
    if man.state == "running":
        break
assert man.state == "running" and man.feet_y == config.GROUND_Y, "Stickman should land back on the ground"
print("[OK] jump goes up and comes back down to the ground")

man2 = Stickman()
man2.start_duck()
assert man2.state == "ducking" and man2.height == config.DUCKING_HEIGHT
man2.stop_duck()
assert man2.state == "running" and man2.height == config.STANDING_HEIGHT
print("[OK] duck lowers the hitbox and un-ducking restores it")

man3 = Stickman()
man3.start_jump()
man3.start_duck()  # should be ignored — can't duck mid-air
assert man3.state == "jumping"
print("[OK] can't duck while airborne")

# --- Obstacles ---
ground_ob = GroundObstacle(x=500)
air_ob = AirObstacle(x=500)
ground_rect, air_rect = ground_ob.get_rect(), air_ob.get_rect()
assert ground_rect.bottom == config.GROUND_Y, "Ground obstacles should sit exactly on the ground line"
assert air_rect.bottom < config.GROUND_Y, "Air obstacles should float above the ground"
ground_ob.update(dt=1.0, speed=300)
assert ground_ob.x == 200, "Obstacle should move left at the given scroll speed"
assert not ground_ob.offscreen()
ground_ob.x = -100
assert ground_ob.offscreen()
print("[OK] obstacles sit at the right height and scroll/despawn correctly")

spawner = ObstacleSpawner()
for _ in range(300):  # ~5 seconds at 60fps-equivalent steps
    spawner.update(dt=1 / 60, speed=300, difficulty=1.0)
assert len(spawner.obstacles) > 0, "Spawner should have produced at least one obstacle by now"
print(f"[OK] ObstacleSpawner produces obstacles over time ({len(spawner.obstacles)} on screen)")

# --- Full game: state transitions, scoring, collision, high score ---
g = Game(headless=True)
assert g.state == MENU
g.handle_keydown(pygame.K_SPACE)
assert g.state == PLAYING
print("[OK] MENU -> PLAYING on SPACE")

for _ in range(120):  # 2 seconds
    g.update(1 / 60)
assert g.score > 0, "Score should increase while playing"
assert g.speed > config.BASE_SCROLL_SPEED, "Speed should ramp up over elapsed time"
print(f"[OK] score increases and difficulty ramps up while playing (score={g.score}, speed={g.speed:.0f})")

# Force a collision by placing an obstacle directly on the stickman
g.spawner.obstacles.append(GroundObstacle(x=g.stickman.x))
g.update(1 / 60)
assert g.state == GAME_OVER, "Game should end when the stickman collides with an obstacle"
print("[OK] collision with an obstacle ends the game")

g.handle_keydown(pygame.K_r)
assert g.state == MENU and g.score == 0
print("[OK] restart resets state and score")

# --- High score persistence ---
highscore.save_high_score(42, path=HIGH_SCORE_TEST_FILE)
assert highscore.load_high_score(path=HIGH_SCORE_TEST_FILE) == 42
assert highscore.load_high_score(path="does_not_exist.json") == 0
os.remove(HIGH_SCORE_TEST_FILE)
print("[OK] high score saves and loads correctly")

# --- Rendering doesn't crash in any state ---
for state in (MENU, PLAYING, GAME_OVER):
    g.state = state
    g.draw()
print("[OK] draw() runs without error in every game state")

pygame.quit()
print("\nAll Stick Runner checks passed.")
