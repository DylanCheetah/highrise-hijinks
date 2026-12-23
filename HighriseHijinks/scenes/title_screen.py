"""Highrise Hijinks - Title Screen

The title screen for the game.
"""

import pygame

from constants import *
import res_mgr
from scenes.game import Game
from scene import Scene


# Classes
# =======
class TitleScreen(Scene):
    def __init__(self):
        # Load fonts
        self.large_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf", 
            TEXT_SIZE_LARGE
        )
        self.med_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf", 
            TEXT_SIZE_MEDIUM
        )

        # Load images
        self.dave = res_mgr.load_anim("images/BuilderDave.png", (32, 64))[5]
        self.dave = pygame.transform.scale_by(self.dave, (2, 2))

        self.hammer = res_mgr.load_image("images/GoldenHammer.png")
        self.hammer = pygame.transform.scale_by(self.hammer, (2, 2))

        # Pre-render text
        self.title = self.large_font.render(
            "Highrise Hijinks", 
            False, 
            TEXT_COLOR_WHITE
        )
        self.hint_text = self.med_font.render(
            "Click or Press Any Key to Start",
            False,
            TEXT_COLOR_WHITE
        )

        # Set initial hint text alpha and alpha increment
        self.hint_alpha = 255
        self.hint_alpha_inc = -.25

    def on_event(self, event: pygame.event.Event) -> None:
        # Start the game when a mouse button or key is pressed
        if (event.type == pygame.MOUSEBUTTONDOWN or
            event.type == pygame.KEYDOWN):
            Game().make_active()

    def update(self, dt: float) -> None:
        # Update hint text alpha
        self.hint_alpha += self.hint_alpha_inc * dt

        if self.hint_alpha < 0 or self.hint_alpha > 255:
            self.hint_alpha_inc = -self.hint_alpha_inc
            self.hint_alpha = pygame.math.clamp(self.hint_alpha, 0, 255)

        self.hint_text.set_alpha(int(self.hint_alpha))

    def draw(self, screen: pygame.Surface) -> None:
        # Get screen rect
        screen_rect = screen.get_rect()

        # Draw main title
        rect = self.title.get_rect()
        rect.midtop = screen_rect.midtop
        rect.y += 16
        screen.blit(self.title, rect)

        # Draw hint text
        rect = self.hint_text.get_rect()
        rect.midbottom = screen_rect.midbottom
        rect.y -= 16
        screen.blit(self.hint_text, rect)

        # Calculate Dave and hammer rects
        rect = self.dave.get_rect()
        rect.center = screen_rect.center

        rect2 = self.hammer.get_rect()
        rect2.midbottom = rect.topright
        rect2.x -= 8
        rect2.y += 32

        # Draw hammer and Dave
        screen.blit(self.hammer, rect2)
        screen.blit(self.dave, rect)
