# Lesson 06: Map Loading - Part 2

Now that we have successfully loaded the tile layers, collisions, and metadata for our game we need to also load the other game objects. In this particular game we have moving platforms and a hammer. Before we can load them, let's create a class for each that will help implement their behaviors. First we need to create an `objects` folder inside our `HighriseHijinks` folder. Then we need to create `HighriseHijinks/objects/platforms.py` with the following content:
```python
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
```

Our `MovingPlatform` class will extend the `pygame.sprite.Sprite` class. Its constructor will require 3 parameters in addition to `self`. `space` is the physics space for our game, `start` is the starting position of the platform, and `dest` is the destination position of the platform. Inside the constructor we must first call the base constructor. Then we need to load the steel tubing platform image and get its rect. Next we need to calculate the start and destination positions of the platform as well as the current position. We will store these 2 values as `pymunk.Vec2d` objects so we can do vector math more easily later. Afterwards we need to create the physics body and shape for our platform. Since moving platforms are moved by the game code rather than the physics engine, we need to set the type of the physics body to kinematic. The shape will be a rectangle and we will set friction to .5 so the player won't slide off the platform. We also need to add the physics body and shape to our physics space. Lastly, we need to create a timer we will use to animate the position of each platform. Our `update` method will accept 1 parameter other than `self`. The `dt` parameter will be the delta time. Inside our `update` method we will calculate the position of the platform using `pygame.math.lerp`. `pygame.math.lerp` interpolates between 2 values based on the third parameter. If the third parameter is 0, the return value will be the first value. If the third parameter is 1, the return value will be the second value. If the third parameter is in between 0 and 1, the return value will lie between the two values. We need to interpolate for both x and y given the start and destination positions. Afterwards, we will update the position of our rectangle. However, we cannot directly set the position of our physics body because it will cause the collision solver to malfunction and allow the player to fall through the platform. To prevent this we need to instead calculate the velocity needed to move the platform to the desired position with the formula `(dest_pos - current_pos) / dt` Then we need to apply the transform of the active camera to our rectangle as well. Next we need to increment our timer by the desired movement percentage times the delta time. If the timer is greater than 1, we will reset it and invert the start and destination positions of the platform to reverse its movement direction. Now we need to create `HighriseHijinks/objects/items.py` with the following content:
```python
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
```

Our `GoldenHammer` class extends `pygame.sprite.Sprite`. Its constructor requires 2 parameters other than `self`. The first parameter is our physics space and the second parameter is the position of our golden hammer. Inside the constructor we first need to load our golden hammer image and get its rect. Since the position of our hammer won't change, we need to set the position of our rect. Then we create a physics body for our hammer. Since our hammer won't move, the type of physics body we need is static and we will sync its position with the position of our rect once in the constructor. Also, our hammer will not affect the physics of other objects. It serves only as a sensor. Therefore we need to set the `sensor` property of its shape to True. Lastly, we will add its body and shape to our physics space. Our `update` method will simply apply the camera transform to the fixed position of the hammer. Now we need to modify `HighriseHijinks/scenes/game.py` like this:
```python
"""Highrise Hijinks - Game

The main game scene.
"""

from typing import Union

import pygame
import pymunk
from pymunk.pygame_util import DrawOptions
import pytmx
from pytmx.util_pygame import load_pygame

from camera import Camera
from constants import *
from objects.items import GoldenHammer
from objects.platforms import MovingPlatform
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
        spawn_point = (0, 0)

        self.tile_layers = []
        self.dbg_layer = pygame.Surface(map_rect.size)
        self.dbg_layer.set_colorkey((0, 0, 0, 255))
        self.dbg_layer.set_alpha(128)

        self.platforms = pygame.sprite.Group()
        self.hammer = pygame.sprite.GroupSingle()

        self.space = pymunk.Space()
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
                        spawn_point = (obj.x, obj.y)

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

        # Create main camera
        cam = Camera(map_rect)
        cam.make_active()
        cam.move_to(*map_rect.bottomleft)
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

        # Update physics space
        self.space.step(dt)

        # Update sprites
        self.platforms.update(dt)
        self.hammer.update(dt)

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

        # Draw debug layer
        self.dbg_layer.fill((0, 0, 0, 0))
        self.space.debug_draw(self.draw_opts)
        rect = self.dbg_layer.get_rect()
        Camera.get_active().apply(rect)
        screen.blit(self.dbg_layer, rect)
```

In our constructor we need to create a sprite group for our platforms and another for our hammer before we process each map layer. Then we add a condition to process the "Objects" layer of our map. We check the "Type" element of each object's properties dict to determine if it is a moving platform or a hammer. Moving platforms will additionally have "DestX" and "DestY" elements in their properties dict which we will pass to the constructor of our `MovingPlatform` class as the last parameter. Each moving platform will be added to the platforms group and the hammer will be added to the hammer group. In our `update` method we will need to update each of our sprite groups and in our `draw` method we will need to draw each of our sprite groups.

If we run our game at this point there should be 2 moving platforms and a golden hammer:
![moving platforms](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/05-moving_platforms.png?raw=true)
![hammer](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/06-hammer.png?raw=true)
