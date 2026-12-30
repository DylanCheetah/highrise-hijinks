"""Highrise Hijinks - Player

Player character classes.
"""

from typing import Any

import pygame
import pymunk

from camera import Camera
from constants import *
import res_mgr


# Classes
# =======
class BuilderDave(pygame.sprite.Sprite):
    def __init__(self, space: pymunk.Space, pos: tuple[float, float]):
        super().__init__()

        # Load stand animation and get rectangle
        self.image = res_mgr.load_anim(
            "images/BuilderDave.png", 
            FRAME_SIZE_TALL
        )[0]
        self.rect = self.image.get_rect()
        self.rect.bottomleft = pos

        # Initialize state
        self.state = PLAYER_STATE_STAND
        self.flip_x = False
        self.frame = 0
        self.frames = res_mgr.load_anim_range(
            "images/BuilderDave.png", 
            FRAME_SIZE_TALL, 
            *ANIM_PLAYER_STAND,
            self.flip_x
        )
        self.force_vec = pygame.Vector2(0, 0)
        self.jump_timer = 3

        # Create physics body
        self.body = pymunk.Body(body_type=pymunk.Body.DYNAMIC)
        self.body.position = self.rect.center
        self.body.velocity_func = self.velocity_func
        self.shape = pymunk.Poly.create_box(self.body, self.rect.size)
        self.shape.collision_type = COL_TYPE_BUILDER_DAVE
        self.shape.mass = 5
        self.shape.friction = 1
        space.add(self.body, self.shape)
        self.body.moment = float("inf")

    def update(self, dt: float) -> None:
        # Update animation
        self.frame += 5 * dt

        if self.frame >= len(self.frames):
            if self.state in [PLAYER_STATE_STAND, PLAYER_STATE_WALK]:
                self.frame = 0

            elif self.state in [PLAYER_STATE_JUMP, PLAYER_STATE_FALL]:
                self.frame = len(self.frames) - 1

        self.image = self.frames[int(self.frame)]

        # Apply impulse
        self.body.apply_impulse_at_local_point(tuple(self.force_vec))

        # Update state
        if self.state in [PLAYER_STATE_STAND, PLAYER_STATE_WALK]:
            # Did we fall off a platform?
            if self.body.velocity.y > 200:
                self.fall()

        elif self.state == PLAYER_STATE_JUMP:
            # Update jump timer
            self.jump_timer -= 5 * dt

            if self.jump_timer <= 0:
                self.fall()

        # Sync sprite position with physics body and apply camera transform
        self.rect.center = self.body.position
        Camera.get_active().apply(self.rect)

    def velocity_func(self, body: pymunk.Body, gravity: tuple, 
                      dampening: float, dt: float) -> None:
        # Update velocity and limit movement
        pymunk.Body.update_velocity(body, gravity, dampening, dt)

        x, y = body.velocity
        body.velocity = (
            pygame.math.clamp(x, -100, 100),
            pygame.math.clamp(y, -100, 400)
        )

    def on_hit_platform(self, arbiter: pymunk.Arbiter, space: pymunk.Space, 
                        obj: Any) -> None:
        # Did the player land on top of a platform?
        if arbiter.normal.y > 0:
            # Transition to stand or walk state
            if self.force_vec.x == 0:
                self.stop(True)

            elif self.force_vec.x < 0:
                self.move_left(True)

            elif self.force_vec.x > 0:
                self.move_right(True)

    def move_left(self, force: bool = False) -> None:
        # Update movement vector
        self.force_vec.x = -100

        # Is the player standing?
        if self.state == PLAYER_STATE_STAND or force:
            # Change the animation to walking left
            self.flip_x = True
            self.frame = 0
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_WALK,
                self.flip_x
            )

            # Update state
            self.state = PLAYER_STATE_WALK

        # Is the player jumping or falling?
        elif self.state in [PLAYER_STATE_JUMP, PLAYER_STATE_FALL]:
            # Change the animation to jumping left
            self.flip_x = True
            self.frame = 1
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_JUMP,
                self.flip_x
            )

    def move_right(self, force: bool = False) -> None:
        # Update movement vector
        self.force_vec.x = 100

        # Is the player standing?
        if self.state == PLAYER_STATE_STAND or force:
            # Change the animation to walking right
            self.flip_x = False
            self.frame = 0
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_WALK,
                self.flip_x
            )

            # Update state
            self.state = PLAYER_STATE_WALK

        # Is the player jumping?
        elif self.state in [PLAYER_STATE_JUMP, PLAYER_STATE_FALL]:
            # Change the animation to jumping left
            self.flip_x = False
            self.frame = 1
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_JUMP,
                self.flip_x
            )

    def stop(self, force: bool = False) -> None:
        # Update movement vector
        self.force_vec.x = 0

        # Is the player walking?
        if self.state == PLAYER_STATE_WALK or force:
            # Change the animation to standing
            self.frame = 0
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_STAND,
                self.flip_x
            )

            # Update state
            self.state = PLAYER_STATE_STAND

    def jump(self) -> None:
        # Is the player standing or walking?
        if self.state in [PLAYER_STATE_STAND, PLAYER_STATE_WALK]:
            # Change the animation to jumping
            self.frame = 0
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_JUMP,
                self.flip_x
            )

            # Update state
            self.state = PLAYER_STATE_JUMP
            self.force_vec.y = -1600
            self.jump_timer = 3

    def fall(self) -> None:
        # Is the player standing, walking, or jumping?
        if self.state in [PLAYER_STATE_STAND, PLAYER_STATE_WALK, PLAYER_STATE_JUMP]:
            # Change the animation state to falling
            self.frame = 0
            self.frames = res_mgr.load_anim_range(
                "images/BuilderDave.png",
                FRAME_SIZE_TALL,
                *ANIM_PLAYER_FALL,
                self.flip_x
            )

            # Update state
            self.state = PLAYER_STATE_FALL
            self.force_vec.y = 0
