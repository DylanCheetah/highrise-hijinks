"""Highrise Hijinks - Enemies

Enemy character classes.
"""

import random

import pygame
import pymunk

from camera import Camera
from constants import *
from objects.projectiles import Poop
import res_mgr
from scene import Scene


# Classes
# =======
class Pigeon(pygame.sprite.Sprite):
    def __init__(self, space: pymunk.Space):
        super().__init__()

        # Set image and rectangle
        self.image = res_mgr.load_anim(
            "images/Pigeon.png",
            FRAME_SIZE_SQUARE
        )[0]
        self.rect = self.image.get_rect()

        # Set initial position
        self.flip_x = random.randrange(0, 2) == 1
        cam_rect = Camera.get_active().rect

        if self.flip_x:
            self.rect.topleft = (
                random.randrange(cam_rect.right, cam_rect.right + 64 - self.rect.w),
                random.randrange(cam_rect.y, cam_rect.y + cam_rect.h - self.rect.h)
            )

        else:
            self.rect.topleft = (
                random.randrange(cam_rect.x - 64, cam_rect.x - self.rect.w),
                random.randrange(cam_rect.y, cam_rect.y + cam_rect.h - self.rect.h)
            )

        # Initialize state
        self.frame = 0
        self.frames = res_mgr.load_anim_range(
            "images/Pigeon.png",
            FRAME_SIZE_SQUARE,
            *ANIM_PIGEON_FLY,
            self.flip_x
        )
        self.poop_timer = 10

        # Create physics body
        self.body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
        self.body.position = self.rect.center
        self.body.velocity = (
            -100 if self.flip_x else 100,
            0
        )
        self.shape = pymunk.Poly.create_box(self.body, self.rect.size)
        self.shape.collision_type = COL_TYPE_PIGEON
        self.shape.sensor = True
        space.add(self.body, self.shape)

    def __del__(self):
        # Try to remove the physics body from the physics space
        try:
            self.body.space.remove(self.body, self.shape)

        except:
            pass

    def update(self, dt: float) -> None:
        # Update animation
        self.frame += 5 * dt

        if self.frame >= len(self.frames):
            self.frame = 0

        self.image = self.frames[int(self.frame)]

        # Sync rect position with physics body
        self.rect.center = self.body.position
        Camera.get_active().apply(self.rect)

        # Has the pigeon left the camera viewport?
        if self.flip_x and self.rect.right < 0:
            self.kill()

        elif not self.flip_x and self.rect.left > Camera.get_active().rect.w:
            self.kill()

        # Update poop timer
        self.poop_timer -= 5 * dt

        if self.poop_timer <= 0:
            # Spawn poop
            rect = self.image.get_rect()
            rect.center = self.body.position
            Scene.get_active().spawn_poop((rect.centerx, rect.bottom))

            # Reset poop timer
            self.poop_timer = 10
