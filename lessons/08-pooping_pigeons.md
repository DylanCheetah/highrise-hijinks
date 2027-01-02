# Lesson 08: Pooping Pigeons

Now that our player character is working as expected, let's add some enemies. In this game we will have pigeons that fly overhead and drop poop to prevent the player from winning. First we need to create `HighriseHijinks/objects/projectiles.py` with the following content:
```python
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
```

Our `Poop` class extends `pygame.sprite.Sprite`. The constructor requires 2 parameters other than `self`. The `space` parameter is the physics space and the `pos` parameter is the initial position of the poop. Inside the constructor we set the image and rectangle for the sprite. We set the top midpoint of the rectangle to the given position. The physics body needs to be dynamic. The physics shape should have a mass of 1 and sensor mode should be enabled. Inside the desstructor we need to remove the physics body and shape from the physics space. Our `update` method requires 1 parameter other than `self`. The `dt` parameter is the delta time. Inside the `update` method we need to sync the rectangle with the physics body and apply the camera transform. Afterwards, if the poop is outside of the camera viewport we will remove it from all sprite groups. Next we need to create `HighriseHijinks/characters/enemies.py` with the following content:
```python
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
```

The `Pigeon` class extends the `pygame.sprite.Sprite` class. The constructor requires one parameter other than `self`. Inside the constructor we set the image and rectangle. Next we randomly set the `flip_x` attribute to True/False. If `flip_x` is True we will set the position to a random location off the left edge of the viewport. Otherwise we will set the position to a random location off the right edge of the viewport. Afterwards we will initialize the animation state and poop timer. Next we create the physics body. The physics body for our pigeon will be kinematic and we will set its horizontal velocity based on the direction the pigeon is facing as indicated by `flip_x`. The physics shape will be set to sensor mode. Our destructor will remove the physics body and shape from the physics space. Our `update` method will require 1 parameter other than `self`. The `dt` parameter will be the delta time. Inside our `update` method we will update the animation state. Next we will sync the rectangle position with the physics body and apply the camera transform. Afterwards we will remove the pigeon from all sprite groups if it has moved outside of the camera viewport. Then we will update the poop timer. If the poop timer is less than or equal to 0 we will spawn poop and reset the poop timer. Next we need to modify `HighriseHijinks/scenes/game.py` like this:
```python
"""Highrise Hijinks - Game

The main game scene.
"""

from typing import Any, Union

import pygame
import pymunk
from pymunk.pygame_util import DrawOptions
import pytmx
from pytmx.util_pygame import load_pygame

from camera import Camera
from characters.enemies import Pigeon
from characters.player import BuilderDave
from constants import *
from objects.items import GoldenHammer
from objects.platforms import MovingPlatform
from objects.projectiles import Poop
from scene import Scene
import res_mgr


# Constants
# =========
SKY_COLOR = (0, 196, 255, 255)


# Classes
# =======
class Game(Scene):
    def __init__(self):
        # Load map
        map = load_pygame("maps/HighriseCity.tmx")
        map_rect = pygame.Rect(
            0, 
            0, 
            map.width * map.tilewidth, 
            map.height * map.tileheight
        )

        self.tile_layers = []
        self.dbg_layer = pygame.Surface(map_rect.size)
        self.dbg_layer.set_colorkey((0, 0, 0, 255))
        self.dbg_layer.set_alpha(128)

        self.platforms = pygame.sprite.Group()
        self.hammer = pygame.sprite.GroupSingle()
        self.player = pygame.sprite.GroupSingle()
        self.pigeons = pygame.sprite.Group()
        self.poop = pygame.sprite.Group()

        self.space = pymunk.Space()
        self.space.gravity = (0, 980)
        self.draw_opts = DrawOptions(self.dbg_layer)
        layer: Union[pytmx.TiledTileLayer, pytmx.TiledObjectGroup]

        for layer in map.visible_layers:
            # Tile layer?
            if layer.name in ["Background", "Foreground"]:
                # Create layer surface
                tile_layer = pygame.Surface(map_rect.size, pygame.SRCALPHA)
                self.tile_layers.append(tile_layer)

                # Fill background layer with light blue
                if layer.name == "Background":
                    tile_layer.fill(SKY_COLOR)

                # Draw tiles to layer surface
                for x, y, tile in layer.tiles():
                    tile_layer.blit(
                        tile, 
                        (x * map.tilewidth, y * map.tileheight)
                    )

            # Collision layer?
            elif layer.name == "Collisions":
                # Create physics bodies
                col: pytmx.TiledObject

                for col in layer:
                    # Static body?
                    if col.properties["Type"] == "StaticBody":
                        # Create static body
                        body = pymunk.Body(body_type=pymunk.Body.STATIC)

                        # Rectangle shape?
                        if col.properties["Shape"] == "Rectangle":
                            rect = pygame.Rect(
                                col.x, 
                                col.y, 
                                col.width, 
                                col.height
                            )
                            shape = pymunk.Poly.create_box(body, rect.size)
                            shape.collision_type = COL_TYPE_ENVIRONMENT
                            shape.friction = .5
                            body.position = rect.center

                        self.space.add(body, shape)

            # Metadata layer?
            elif layer.name == "Metadata":
                # Load metadata
                obj: pytmx.TiledObject

                for obj in layer:
                    # Spawn point?
                    if obj.properties["Type"] == "SpawnPoint":
                        self.player.add(
                            BuilderDave(self.space, (obj.x, obj.y))
                        )

            # Objects layer?
            elif layer.name == "Objects":
                # Load objects
                obj: pytmx.TiledObject

                for obj in layer:
                    # Moving platform?
                    if obj.properties["Type"] == "MovingPlatform":
                        self.platforms.add(
                            MovingPlatform(
                                self.space,
                                (
                                    obj.x, 
                                    obj.y
                                ),
                                (
                                    obj.properties["DestX"], 
                                    obj.properties["DestY"]
                                )
                            )
                        )

                    # Golden hammer?
                    elif obj.properties["Type"] == "GoldenHammer":
                        self.hammer.add(
                            GoldenHammer(self.space, (obj.x, obj.y))
                        )

        # Setup collision handlers
        try:
            self.space.on_collision(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_ENVIRONMENT,
                begin=self.player.sprite.on_hit_platform
            )
            self.space.on_collision(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_MOVING_PLATFORM,
                begin=self.player.sprite.on_hit_platform
            )

        except AttributeError:
            handler = self.space.add_collision_handler(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_ENVIRONMENT
            )
            handler.begin = self.player.sprite.on_hit_platform

            handler = self.space.add_collision_handler(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_MOVING_PLATFORM
            )
            handler.begin = self.player.sprite.on_hit_platform

        # Create main camera
        cam = Camera(map_rect)
        cam.make_active()
        cam.center_on(*self.player.sprite.body.position)

        # Setup pigeon spawn timer
        self.pigeon_spawn_timer = 10

    def on_event(self, event: pygame.event.Event) -> None:
        # Handle key down
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                self.player.sprite.move_left()

            elif event.key == pygame.K_d:
                self.player.sprite.move_right()

            elif event.key == pygame.K_j:
                self.player.sprite.jump()

        # Handle key up
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                self.player.sprite.stop()

            elif event.key == pygame.K_d:
                self.player.sprite.stop()

            elif event.key == pygame.K_j:
                self.player.sprite.fall()

    def update(self, dt: float) -> None:
        # Update pigeon spawn timer
        self.pigeon_spawn_timer -= 5 * dt

        if self.pigeon_spawn_timer <= 0:
            # Spawn a pigeon and reset the spawn timer
            self.pigeons.add(Pigeon(self.space))
            self.pigeon_spawn_timer = 10

        # Update physics space
        self.space.step(dt)

        # Update sprites
        self.platforms.update(dt)
        self.hammer.update(dt)
        self.player.update(dt)
        self.pigeons.update(dt)
        self.poop.update(dt)

        # Update the camera position
        Camera.get_active().center_on(*self.player.sprite.body.position)

    def draw(self, screen: pygame.Surface) -> None:
        # Draw the tile layers
        layer: pygame.Surface

        for layer in self.tile_layers:
            rect = layer.get_rect()
            Camera.get_active().apply(rect)
            screen.blit(layer, rect)

        # Draw the sprites
        self.platforms.draw(screen)
        self.hammer.draw(screen)
        self.player.draw(screen)
        self.pigeons.draw(screen)
        self.poop.draw(screen)

        # Draw debug layer
        self.dbg_layer.fill((0, 0, 0, 0))
        self.space.debug_draw(self.draw_opts)
        rect = self.dbg_layer.get_rect()
        Camera.get_active().apply(rect)
        screen.blit(self.dbg_layer, rect)

    def spawn_poop(self, pos: tuple[float, float]) -> None:
        self.poop.add(Poop(self.space, pos))
```

In our constructor we need to create sprite groups for our pigeons and poop. We also need to create a pigeon spawn timer. In our `update` method we need to update our pigeon spawn timer. If it is less than or equal to 0 we will spawn a pigeon and reset it. We also need to update our pigeon and poop sprite groups. In our `draw` method we need to draw our pigeon and poop sprite groups. We also need to add a `spawn_poop` method which will be called by our pigeons to spawn poop.

If we run our game at this point we should see pigeons flying by and dropping poop periodically:
![pooping pigeons](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/09-pooping_pigeons.png?raw=true)
