"""
Stick Runner — game entities.

The stickman here is the same idea as the original stickman_fail.py
(a walking figure), rebuilt as a real animated sprite: gravity, a jump
arc, a duck pose, and a running-leg cycle driven by a phase angle instead
of hand-picked ASCII frames.
"""

import math
import random

import pygame

import config


class Stickman:
    def __init__(self):
        self.x = config.STICKMAN_X
        self.vel_y = 0.0
        self.state = "running"  # running | jumping | ducking
        self.run_phase = 0.0
        self.feet_y = config.GROUND_Y  # y coordinate of the ground contact point

    @property
    def height(self):
        return config.DUCKING_HEIGHT if self.state == "ducking" else config.STANDING_HEIGHT

    @property
    def on_ground(self):
        return self.state in ("running", "ducking")

    def start_jump(self):
        if self.on_ground:
            self.vel_y = config.JUMP_VELOCITY
            self.state = "jumping"

    def start_duck(self):
        if self.state == "running":
            self.state = "ducking"

    def stop_duck(self):
        if self.state == "ducking":
            self.state = "running"

    def update(self, dt, speed_factor):
        if self.state == "jumping":
            self.vel_y += config.GRAVITY * dt
            self.feet_y += self.vel_y * dt
            if self.feet_y >= config.GROUND_Y:
                self.feet_y = config.GROUND_Y
                self.vel_y = 0.0
                self.state = "running"
        else:
            self.feet_y = config.GROUND_Y

        if self.on_ground:
            self.run_phase += dt * speed_factor * 8.0

    def get_rect(self):
        h = self.height
        width = 34 if self.state != "ducking" else 44
        top = self.feet_y - h
        return pygame.Rect(int(self.x - width / 2), int(top), width, h)

    def draw(self, surface):
        cx = self.x
        feet = self.feet_y

        if self.state == "ducking":
            head_y = feet - config.DUCKING_HEIGHT
            hip_y = feet - config.DUCKING_HEIGHT * 0.4
            pygame.draw.circle(surface, config.BLACK, (int(cx - 12), int(head_y)), 9)
            pygame.draw.line(surface, config.BLACK, (cx - 4, head_y + 6), (cx + 16, hip_y), 4)
            pygame.draw.line(surface, config.BLACK, (cx + 16, hip_y), (cx + 22, feet), 4)
            pygame.draw.line(surface, config.BLACK, (cx - 10, hip_y + 4), (cx - 20, feet), 4)
            return

        head_y = feet - config.STANDING_HEIGHT
        neck = (cx, head_y + 10)
        hip = (cx, feet - 26)

        pygame.draw.circle(surface, config.BLACK, (int(cx), int(head_y)), 10)
        pygame.draw.line(surface, config.BLACK, neck, hip, 4)

        if self.state == "jumping":
            # Tucked, mid-air pose: knees up, arms out for balance.
            pygame.draw.line(surface, config.BLACK, neck, (cx - 16, neck[1] + 14), 4)
            pygame.draw.line(surface, config.BLACK, neck, (cx + 16, neck[1] + 14), 4)
            pygame.draw.line(surface, config.BLACK, hip, (cx - 12, hip[1] + 16), 4)
            pygame.draw.line(surface, config.BLACK, (cx - 12, hip[1] + 16), (cx - 6, feet), 4)
            pygame.draw.line(surface, config.BLACK, hip, (cx + 12, hip[1] + 16), 4)
            pygame.draw.line(surface, config.BLACK, (cx + 12, hip[1] + 16), (cx + 6, feet), 4)
            return

        # Running cycle: legs and arms swing opposite each other via sin/cos.
        swing = math.sin(self.run_phase)
        leg_reach, arm_reach = 22, 16

        knee1 = (cx + swing * leg_reach, hip[1] + 16)
        foot1 = (knee1[0] + swing * 6, feet)
        knee2 = (cx - swing * leg_reach, hip[1] + 16)
        foot2 = (knee2[0] - swing * 6, feet)
        pygame.draw.line(surface, config.BLACK, hip, knee1, 4)
        pygame.draw.line(surface, config.BLACK, knee1, foot1, 4)
        pygame.draw.line(surface, config.BLACK, hip, knee2, 4)
        pygame.draw.line(surface, config.BLACK, knee2, foot2, 4)

        hand1 = (cx - swing * arm_reach, neck[1] + 18)
        hand2 = (cx + swing * arm_reach, neck[1] + 18)
        pygame.draw.line(surface, config.BLACK, neck, hand1, 3)
        pygame.draw.line(surface, config.BLACK, neck, hand2, 3)


class Obstacle:
    """Base: something scrolling toward the stickman from the right."""

    kind = "obstacle"

    def __init__(self, x):
        self.x = x
        self.passed = False  # scored once, when it goes behind the stickman

    def update(self, dt, speed):
        self.x -= speed * dt

    def offscreen(self):
        return self.x < -60

    def get_rect(self):
        raise NotImplementedError

    def draw(self, surface):
        raise NotImplementedError


class GroundObstacle(Obstacle):
    """A low hurdle — jump over it."""

    kind = "ground"

    def __init__(self, x):
        super().__init__(x)
        self.width = random.choice([22, 28, 34])
        self.height = random.choice([32, 44, 56])

    def get_rect(self):
        return pygame.Rect(int(self.x - self.width / 2), config.GROUND_Y - self.height, self.width, self.height)

    def draw(self, surface):
        pygame.draw.rect(surface, config.ACCENT, self.get_rect())


class AirObstacle(Obstacle):
    """A low-flying obstacle at head height — duck under it."""

    kind = "air"

    def __init__(self, x):
        super().__init__(x)
        self.width = 46
        self.height = 22
        self.clearance = 46  # gap between the obstacle's bottom and the ground

    def get_rect(self):
        bottom = config.GROUND_Y - self.clearance
        return pygame.Rect(int(self.x - self.width / 2), int(bottom - self.height), self.width, self.height)

    def draw(self, surface):
        rect = self.get_rect()
        pygame.draw.rect(surface, (60, 110, 190), rect, border_radius=6)


class ObstacleSpawner:
    def __init__(self):
        self.obstacles = []
        self.time_since_spawn = 0.0
        self.next_gap = random.uniform(config.MAX_SPAWN_GAP * 0.6, config.MAX_SPAWN_GAP)

    def update(self, dt, speed, difficulty):
        self.time_since_spawn += dt
        gap = max(config.MIN_SPAWN_GAP, config.MAX_SPAWN_GAP - difficulty * (config.MAX_SPAWN_GAP - config.MIN_SPAWN_GAP))
        if self.time_since_spawn >= self.next_gap:
            self.time_since_spawn = 0.0
            self.next_gap = random.uniform(gap * 0.8, gap * 1.3)
            cls = random.choice([GroundObstacle, AirObstacle])
            self.obstacles.append(cls(config.SCREEN_WIDTH + 40))

        for obstacle in self.obstacles:
            obstacle.update(dt, speed)
        self.obstacles = [o for o in self.obstacles if not o.offscreen()]

    def draw(self, surface):
        for obstacle in self.obstacles:
            obstacle.draw(surface)
