"""Highrise Hijinks - Game

The main game scene.
"""

import pygame

from camera import Camera
from constants import *
from scene import Scene
import res_mgr


# Classes
# =======
class Game(Scene):
    def __init__(self):
        # Load images
        self.hammer = res_mgr.load_image("images/GoldenHammer.png")

        # Create main camera
        bounds = pygame.display.get_surface().get_rect()
        bounds.w *= 2
        bounds.h *= 2
        Camera(bounds).make_active()
        self.cam_inc = pygame.math.Vector2(0, 0)

    def on_event(self, event: pygame.event.Event) -> None:
        # Handle key down
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                self.cam_inc.x = -200

            elif event.key == pygame.K_d:
                self.cam_inc.x = 200

            elif event.key == pygame.K_w:
                self.cam_inc.y = -200

            elif event.key == pygame.K_s:
                self.cam_inc.y = 200

        # Handle key up
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                self.cam_inc.x = 0

            elif event.key == pygame.K_d:
                self.cam_inc.x = 0

            elif event.key == pygame.K_w:
                self.cam_inc.y = 0

            elif event.key == pygame.K_s:
                self.cam_inc.y = 0

    def update(self, dt: float) -> None:
        # Update the camera position
        Camera.get_active().move(
            self.cam_inc.x * dt,
            self.cam_inc.y * dt
        )

    def draw(self, screen: pygame.Surface) -> None:
        # Get the map rectangle
        map_rect = Camera.get_active().bounds

        # Calculate the rectangle for each hammer so that there will be
        # a hammer in each corner of the map and at each midpoint.
        hammers = []

        rect = self.hammer.get_rect()
        rect.topleft = map_rect.topleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.topright = map_rect.topright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.bottomleft = map_rect.bottomleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.bottomright = map_rect.bottomright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midtop = map_rect.midtop
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midbottom = map_rect.midbottom
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midleft = map_rect.midleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midright = map_rect.midright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        # Draw all hammers
        screen.blits(hammers)
