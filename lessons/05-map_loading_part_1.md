# Lesson 05: Map Loading - Part 1

Now that we have implemented our camera system and tested it, we can write the code to load the actual map for our game. If you wish to inspect the map you can open `HighriseHijinks/maps/HighriseCity.tmx` in Tiled to view it. To load our map we will need to modify `HighriseHijinks/scenes/game.py` like this:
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
                        spawn_point = (obj.x, obj.y)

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

    def draw(self, screen: pygame.Surface) -> None:
        # Draw the tile layers
        layer: pygame.Surface

        for layer in self.tile_layers:
            rect = layer.get_rect()
            Camera.get_active().apply(rect)
            screen.blit(layer, rect)

        # Draw debug layer
        self.dbg_layer.fill((0, 0, 0, 0))
        self.space.debug_draw(self.draw_opts)
        rect = self.dbg_layer.get_rect()
        Camera.get_active().apply(rect)
        screen.blit(self.dbg_layer, rect)
```

In our constructor we need to start by loading our map file. The `pytmx.pygame_util` module has a function for loading Tiled map files which we can use for this. Next we need to calculate the rectangle for our map. Our map object has `width` and `height` properties, but they are given in tile units. So we need to multiply them by the `tilewidth` and `tileheight` properties respectively to calculate the size of the map rectangle. We set our spawn point to (0, 0) initially. Then we create a list to hold our tile layers and a debug layer which will be used to display debug info. Our debug layer will be an RGB surface with a color key and 50% surface alpha. Next we create a pymunk physics space and set its gravity to 980 units in the downwards direction. Then we create a `pymunk.util_pygame.DrawOptions` instance that will draw to our debug layer. Next we need to iterate over the `visible_layers` property of our map object. To help autocomplete work properly we will declare the type of our `layer` variable to be `Union[pytmx.TiledTileLayer, pytmx.TiledObjectGroup]` before our for loop. Each layer of our map will be either a tile layer or an object layer. For this particular map the "Background" and "Foreground" layers are tile layers. A tile layer contains a grid of tiles. To draw them efficiently we need to first create a surface for each tile layer. Then we can iterate over each tile as returned by the `tiles` method of the current tile layer. For each tile there will be `x`, `y`, and `tile` values. The coordinates for each tile are given in tile units. So we will need to multiply `x` by `map.tilewidth` and `y` by `map.tileheight` to get the coordinates in pixels. Then we can blit the tile surface to the current tile layer surface. Notice that we also fill the background surface with our sky color before drawing tiles to it. The "Collisions" layer is an object layer. We will iterate over the objects in it and create physics bodies as needed. The "Type" value in the properties dict tells us what type of physics body each object is and the "Shape" value in the properties dict tells us what type of shape each object is. Notice that we set friction to .5 on each collision shape. This will prevent the player from sliding off static platforms. The "Metadata" layer is an object layer as well. It contains our spawn point which we will need to load as well. After our map is loaded we need to create our main camera using the map rect as its bounds. Next we need to rewrite our `update` method so it updates our physics space after updating the camera. And our `draw` method needs to draw each of our tile layers. Notice that we apply our camera to the rect for each tile layer so we can scroll. After we draw our tile layers we need to draw our debug layer. Notice that it scrolls as well.

If we run our game at this point we should see this:
![map loading part 1](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/04-map_loading_part_1.png?raw=true)
