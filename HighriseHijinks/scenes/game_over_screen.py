"""Highrise Hijinks - Game Over Screen

The game over screen shown after we win or lose.
"""

import pygame

from constants import *
import res_mgr
from scene import Scene


# Classes
# =======
class GameOverScreen(Scene):
    def __init__(self, msg: str):
        # Load fonts
        self.large_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf",
            TEXT_SIZE_LARGE
        )

        # Pre-render message
        self.msg = self.large_font.render(msg, False, TEXT_COLOR_WHITE)

        # Initialize state
        self.restart_timer = 10

    def update(self, dt: float) -> None:
        # Update restart timer
        self.restart_timer -= 5 * dt

        if self.restart_timer <= 0:
            # Return to title screen
            from scenes.title_screen import TitleScreen
            TitleScreen().make_active()

    def draw(self, screen: pygame.Surface) -> None:
        # Draw game over message
        screen_rect = screen.get_rect()
        rect = self.msg.get_rect()
        rect.center = screen_rect.center
        screen.blit(self.msg, rect)
