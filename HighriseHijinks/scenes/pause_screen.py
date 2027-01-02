"""Highrise Hijinks - Pause Screen

The pause screen for our game.
"""

import pygame

from constants import *
import res_mgr
from scene import Scene


# Classes
# =======
class PauseScreen(Scene):
    def __init__(self):
        # Load fonts
        self.large_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf",
            TEXT_SIZE_LARGE
        )

        # Pre-render pause message
        self.msg = self.large_font.render("Paused", False, TEXT_COLOR_WHITE)

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        # Draw the pause message
        screen_rect = screen.get_rect()
        rect = self.msg.get_rect()
        rect.center = screen_rect.center
        screen.blit(self.msg, rect)
