"""Stick Runner — shared constants."""

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
FPS = 60

GROUND_Y = 320

# Colors
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
SKY = (235, 244, 250)
GROUND_COLOR = (90, 90, 90)
ACCENT = (220, 70, 70)
FADED = (150, 150, 150)

# Physics
GRAVITY = 1800.0            # px/s^2
JUMP_VELOCITY = -650.0      # px/s (negative = up)
STICKMAN_X = 120            # fixed horizontal position on screen
STANDING_HEIGHT = 70
DUCKING_HEIGHT = 40

# Difficulty / scrolling
BASE_SCROLL_SPEED = 300.0   # px/s
MAX_SCROLL_SPEED = 750.0
SPEEDUP_PER_SECOND = 4.0    # how fast the game accelerates
DIFFICULTY_RAMP_SECONDS = 45.0   # time to go from easiest to hardest

MIN_SPAWN_GAP = 0.7         # seconds, at max difficulty
MAX_SPAWN_GAP = 1.8         # seconds, at the very start

HIGH_SCORE_FILE = "stickrunner_highscore.json"
