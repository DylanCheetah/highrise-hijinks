# Lesson 09: Game Over Screen

Now that we have finished our pooping pigeons we need to add a way to win/lose the game. For this game our win condition will be reaching the golden hammer and our lose conditions will be falling off the buildings or getting hit by falling poop. Whenever we win or lose we will still show a game over screen. However, the message on it will reflect whether we won or lost. So we will start by creating our game over screen. Create `HighriseHijinks/scenes/game_over_screen.py` with the following content:
```python
"""Highrise Hijinks - Game Over Screen

The game over screen shown after we win or lose.
"""

import pygame

from constants import *
import res_mgr
from scene import Scene


# Classes
# =======
class GameOverScreen(Scene):
    def __init__(self, msg: str):
        # Load fonts
        self.large_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf",
            TEXT_SIZE_LARGE
        )

        # Pre-render message
        self.msg = self.large_font.render(msg, False, TEXT_COLOR_WHITE)

        # Initialize state
        self.restart_timer = 10

    def update(self, dt: float) -> None:
        # Update restart timer
        self.restart_timer -= 5 * dt

        if self.restart_timer <= 0:
            # Return to title screen
            from scenes.title_screen import TitleScreen
            TitleScreen().make_active()

    def draw(self, screen: pygame.Surface) -> None:
        # Draw game over message
        screen_rect = screen.get_rect()
        rect = self.msg.get_rect()
        rect.center = screen_rect.center
        screen.blit(self.msg, rect)
```

Our `GameOverScreen` class will extend our `Scene` class. Its constructor will require 1 parameter other than `self`. The `msg` parameter will control what message will be displayed. Inside our constructor we will load our large font, pre-render our game over message, and initialize our restart timer. Our `update` method will require 1 parameter other than `self`. The `dt` parameter is the delta time. Inside our `update` method we will update our restart timer. If our restart timer is less than or equal to 0 we will switch back to our title screen. Our `draw` method requires 1 parameter other than `self`. The `screen` parameter is the display surface. Inside our `draw` method we will blit our game over message to the center of the display surface. Next we need to modify `HighriseHijinks/scenes/game.py` like this:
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
from scenes.game_over_screen import GameOverScreen
import res_mgr


# Constants
# =========
SKY_COLOR = (0, 196, 255, 255)


# Classes
# =======
class Game(Scene):
    def __init__(self):
        # Initialize game state
        self.game_over = False
        self.game_over_screen: GameOverScreen = None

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
            self.space.on_collision(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_GOLDEN_HAMMER,
                begin=self.on_player_hit_hammer
            )
            self.space.on_collision(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_POOP,
                begin=self.on_player_hit_poop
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

            handler = self.space.add_collision_handler(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_GOLDEN_HAMMER
            )
            handler.begin = self.on_player_hit_hammer

            handler = self.space.add_collision_handler(
                COL_TYPE_BUILDER_DAVE,
                COL_TYPE_POOP
            )
            handler.begin = self.on_player_hit_poop

        # Create main camera
        cam = Camera(map_rect)
        cam.make_active()
        cam.center_on(*self.player.sprite.body.position)

        # Setup pigeon spawn timer
        self.pigeon_spawn_timer = 10

    def on_event(self, event: pygame.event.Event) -> None:
        # Is the game over?
        if self.game_over:
            return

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

    def on_player_hit_hammer(self, arbiter: pymunk.Arbiter, 
                             space: pymunk.Space, obj: Any) -> None:
        # Create game over screen and set game over state
        self.game_over_screen = GameOverScreen("Goal!")
        self.game_over = True

    def on_player_hit_poop(self, arbiter: pymunk.Arbiter,
                           space: pymunk.Space, obj: Any) -> None:
        # Create game over screen and set game over state
        self.game_over_screen = GameOverScreen("Game Over")
        self.game_over = True

    def update(self, dt: float) -> None:
        # Is the game over?
        if self.game_over:
            self.game_over_screen.update(dt)
            return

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

        # Did the player fall off the buildings?
        if self.player.sprite.rect.y > Camera.get_active().rect.h:
            # Create game over screen and set game over state
            self.game_over_screen = GameOverScreen("Game Over")
            self.game_over = True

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

        # Is the game over?
        if self.game_over:
            self.game_over_screen.draw(screen)

    def spawn_poop(self, pos: tuple[float, float]) -> None:
        self.poop.add(Poop(self.space, pos))
```

Inside our constructor we will add a game over flag and an attribute to hold a game over screen. We will also add 2 more collision handlers. One for when the player hits the hammer and one for when the player hits poop. Inside our `on_event` method we will return if the game over flag is True. Our `on_player_hit_hammer` and `on_player_hit_poop` methods will both create a game over screen and set the game over flag to True. But the message they show will differ. At the top of our `update` method we will need to update the game over screen and return if the game over flag is True. At the bottom of our `update` method we will need to create a game over screen and set the game over flag to True if the player has fallen outside of the camera viewport. And at the bottom of our `draw` method we will need to draw our game over screen if the game over flag is set to True.

If we run our game at this point we should get a game over screen whenever we reach the hammer, fall off the buildings, or get hit by falling poop:
![goal](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/10-goal.png?raw=true)
![fall](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/11-fall.png?raw=true)
![hit by poop](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/12-hit_by_poop.png?raw=true)
