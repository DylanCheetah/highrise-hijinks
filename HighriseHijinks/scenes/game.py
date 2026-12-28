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
