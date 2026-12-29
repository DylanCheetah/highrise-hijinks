"""Highrise Hijinks - Items

Item classes.
"""

import pygame
import pymunk

from camera import Camera
from constants import *
import res_mgr


# Classes
# =======
class GoldenHammer(pygame.sprite.Sprite):
    def __init__(self, space: pymunk.Space, pos: tuple[float, float]):
        super().__init__()

        # Load image and get rect
        self.image = res_mgr.load_image("images/GoldenHammer.png")
        self.rect = self.image.get_rect()

        # Calculate position
        self.pos = pos
        self.rect.topleft = pos

        # Create physics body
        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.body.position = self.rect.center
        self.shape = pymunk.Poly.create_box(self.body, self.rect.size)
        self.shape.collision_type = COL_TYPE_GOLDEN_HAMMER
        self.shape.sensor = True
        space.add(self.body, self.shape)

    def update(self, dt: float):
        # Apply camera transform to fixed position
        self.rect.topleft = self.pos
        Camera.get_active().apply(self.rect)
