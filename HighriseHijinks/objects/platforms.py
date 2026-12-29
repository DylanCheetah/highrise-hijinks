"""Highrise Hijinks - Platforms

Platform classes.
"""

import pygame
import pymunk

from camera import Camera
from constants import *
import res_mgr


# Classes
# =======
class MovingPlatform(pygame.sprite.Sprite):
    def __init__(self, space: pymunk.Space, start: tuple[float, float], 
                 dest: tuple[float, float]):
        super().__init__()

        # Load image and set rect
        self.image = res_mgr.load_image("images/SteelTubingPlatform.png")
        self.rect = self.image.get_rect()

        # Calculate start pos, dest pos, and pos
        self.start_pos = pymunk.Vec2d(*start)
        self.dest_pos = pymunk.Vec2d(*dest)
        self.pos = self.start_pos

        # Create physics body
        self.body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
        self.shape = pymunk.Poly.create_box(self.body, self.rect.size)
        self.shape.collision_type = COL_TYPE_MOVING_PLATFORM
        self.shape.friction = .5
        space.add(self.body, self.shape)

        # Initialize lerp timer
        self.lerp_timer = 0

    def update(self, dt: float) -> None:
        # Update position
        # Note: You must use velocity to drive the platform position in order
        # to avoid bugs where objects fall through the moving platform.
        self.pos = pymunk.Vec2d(
            pygame.math.lerp(
                self.start_pos[0], 
                self.dest_pos[0], 
                self.lerp_timer
            ),
            pygame.math.lerp(
                self.start_pos[1],
                self.dest_pos[1],
                self.lerp_timer
            )
        )
        self.rect.topleft = self.pos
        self.body.velocity = (self.rect.center - self.body.position) / dt

        # Apply camera transform
        Camera.get_active().apply(self.rect)

        # Update lerp timer
        self.lerp_timer += .5 * dt

        if self.lerp_timer > 1:
            self.lerp_timer = 0
            self.start_pos, self.dest_pos = self.dest_pos, self.start_pos
