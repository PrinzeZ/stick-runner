"""
Stick Runner — a stickman endless-runner.

Controls: SPACE / UP = jump, DOWN = duck, R = restart after game over, ESC = quit.
Run with: python game.py
"""

import sys

import pygame

import config
import highscore
from entities import ObstacleSpawner, Stickman

MENU, PLAYING, GAME_OVER = "menu", "playing", "game_over"


class Game:
    def __init__(self, headless=False):
        pygame.init()
        pygame.font.init()
        flags = 0
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), flags)
        pygame.display.set_caption("Stick Runner")
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("arial", 36, bold=True)
        self.font = pygame.font.SysFont("arial", 22)
        self.headless = headless
        self.high_score = highscore.load_high_score()
        self.reset()

    def reset(self):
        self.state = MENU
        self.stickman = Stickman()
        self.spawner = ObstacleSpawner()
        self.elapsed = 0.0
        self.distance = 0.0
        self.speed = config.BASE_SCROLL_SPEED

    @property
    def score(self):
        return int(self.distance / 10)

    @property
    def difficulty(self):
        return min(1.0, self.elapsed / config.DIFFICULTY_RAMP_SECONDS)

    # -----------------------------------------------------------------
    def handle_keydown(self, key):
        if key == pygame.K_ESCAPE:
            return False
        if self.state == MENU and key in (pygame.K_SPACE, pygame.K_UP):
            self.state = PLAYING
        elif self.state == PLAYING:
            if key in (pygame.K_SPACE, pygame.K_UP):
                self.stickman.start_jump()
            elif key == pygame.K_DOWN:
                self.stickman.start_duck()
        elif self.state == GAME_OVER and key == pygame.K_r:
            self.reset()
        return True

    def handle_keyup(self, key):
        if self.state == PLAYING and key == pygame.K_DOWN:
            self.stickman.stop_duck()

    # -----------------------------------------------------------------
    def update(self, dt):
        if self.state != PLAYING:
            return

        self.elapsed += dt
        self.speed = config.BASE_SCROLL_SPEED + (config.MAX_SCROLL_SPEED - config.BASE_SCROLL_SPEED) * self.difficulty
        self.distance += self.speed * dt

        self.stickman.update(dt, speed_factor=self.speed / config.BASE_SCROLL_SPEED)
        self.spawner.update(dt, self.speed, self.difficulty)

        player_rect = self.stickman.get_rect()
        for obstacle in self.spawner.obstacles:
            if player_rect.colliderect(obstacle.get_rect()):
                self.state = GAME_OVER
                if self.score > self.high_score:
                    self.high_score = self.score
                    highscore.save_high_score(self.high_score)
                break

    # -----------------------------------------------------------------
    def draw(self):
        self.screen.fill(config.SKY)
        pygame.draw.line(self.screen, config.GROUND_COLOR, (0, config.GROUND_Y), (config.SCREEN_WIDTH, config.GROUND_Y), 3)

        self.spawner.draw(self.screen)
        self.stickman.draw(self.screen)

        score_surf = self.font.render(f"Score: {self.score}", True, config.BLACK)
        self.screen.blit(score_surf, (config.SCREEN_WIDTH - score_surf.get_width() - 16, 16))
        hs_surf = self.font.render(f"Best: {self.high_score}", True, config.FADED)
        self.screen.blit(hs_surf, (config.SCREEN_WIDTH - hs_surf.get_width() - 16, 42))

        if self.state == MENU:
            self._center_text("STICK RUNNER", self.font_big, config.SCREEN_HEIGHT // 2 - 30)
            self._center_text("SPACE / UP to start — DOWN to duck", self.font, config.SCREEN_HEIGHT // 2 + 14)
        elif self.state == GAME_OVER:
            self._center_text("GAME OVER", self.font_big, config.SCREEN_HEIGHT // 2 - 40)
            self._center_text(f"Score: {self.score}   Best: {self.high_score}", self.font, config.SCREEN_HEIGHT // 2)
            self._center_text("R to restart — ESC to quit", self.font, config.SCREEN_HEIGHT // 2 + 28)

        pygame.display.flip()

    def _center_text(self, text, font, y):
        surf = font.render(text, True, config.BLACK)
        self.screen.blit(surf, ((config.SCREEN_WIDTH - surf.get_width()) // 2, y))

    # -----------------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(config.FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    running = self.handle_keydown(event.key)
                elif event.type == pygame.KEYUP:
                    self.handle_keyup(event.key)

            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
