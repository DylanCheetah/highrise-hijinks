"""Highrise Hijinks - Projectiles

Projectile classes.
"""

import pygame
import pymunk

from camera import Camera
from constants import *
import res_mgr


# Classes
# =======
class Poop(pygame.sprite.Sprite):
    def __init__(self, space: pymunk.Space, pos: tuple[float, float]):
        super().__init__()

        # Set image and rectangle
        self.image = res_mgr.load_image("images/Poop.png")
        self.rect = self.image.get_rect()
        self.rect.midtop = pos

        # Create physics body
        self.body = pymunk.Body(body_type=pymunk.Body.DYNAMIC)
        self.body.position = self.rect.center
        self.shape = pymunk.Poly.create_box(self.body, self.rect.size)
        self.shape.collision_type = COL_TYPE_POOP
        self.shape.mass = 1
        self.shape.sensor = True
        space.add(self.body, self.shape)

    def __del__(self):
        # Try to remove the physics body and shape from the physics space
        try:
            self.body.space.remove(self.body, self.shape)

        except:
            pass

    def update(self, dt: float) -> None:
        # Sync rect with physics body and apply camera transform
        self.rect.center = self.body.position
        Camera.get_active().apply(self.rect)

        # Has the poop fallen outside of the camera viewport?
        if self.rect.y > Camera.get_active().rect.h:
            self.kill()
