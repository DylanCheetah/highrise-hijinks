# Lesson 07: Builder Dave

Now that our map is fully loaded we can add our player character, Builder Dave. Before we begin we will need to add an additional function to our resource manager. Open `HighriseHijinks/res_mgr.py` and modify it like this:
```python
"""Highrise Hijinks - Resource Manager

A resource management system that handles loading and caching of game assets.
"""

import functools
from typing import List, Sequence

import pygame


# Functions
# =========
@functools.cache
def load_font(filename: str, size: int) -> pygame.font.Font:
    """Load a font.
    
    Params:
    filename - the name of the font file to load
    size     - the size of the font to load
    
    Returns:
    a font object
    """
    return pygame.font.Font(filename, size)


@functools.cache
def load_image(filename: str) -> pygame.Surface:
    """Load an image.
    
    Params:
    filename - the name of the image file to load
    
    Returns:
    a surface object
    """
    return pygame.image.load(filename).convert_alpha()


@functools.cache
def load_anim(filename: str, frame_size: Sequence) -> List[pygame.Surface]:
    """Load a spritesheet animation.
    
    Params:
    filename   - the name of the image file to load
    frame_size - the size of each frame
    
    Returns:
    a list of animation frames
    """
    # Load the spritesheet image
    spritesheet = load_image(filename)

    # Split the spritesheet into frames
    frames = []

    for y in range(0, spritesheet.get_height(), frame_size[1]):
        for x in range(0, spritesheet.get_width(), frame_size[0]):
            frames.append(spritesheet.subsurface(x, y, *frame_size))

    return frames


@functools.cache
def load_anim_range(
    filename: str, 
    frame_size: Sequence, 
    start: int, 
    end: int, 
    flip_x: bool = False, 
    flip_y: bool = False
) -> List[pygame.Surface]:
    """Load a range of frames from a spritesheet animation.
    
    Params:
    filename - the name of each image file to load
    frame_size - the size of each frame
    start - the index of the first frame
    end - the index of the last frame
    flip_x - if True, flip each frame horizontally
    flip_y - if True, flip each frame vertically
    
    Returns:
    a list of animation frames
    """
    # Load the animation range
    frames = load_anim(filename, frame_size)[start:end]

    # Flip?
    if flip_x or flip_y:
        frames = [
            pygame.transform.flip(frame, flip_x, flip_y) 
            for frame in frames
        ]

    # Return frames
    return frames
```

Our new `load_anim_range` function accepts 6 parameters. The `filename` parameter is the image file to load, the `frame_size` parameter is the size of each animation frame, the `start` parameter is the index of the first frame to load, the `end` parameter is the index of the last frame to load, the `flip_x` parameter determines if each frame should be flipped horizontally, and the `flip_y` parameter determines if each frame should be flipped vertically. The return value is a list of animation frames. Next we need to create a `characters` folder inside our `HighriseHijinks` folder. Afterwards we need to create `HighriseHijinks/characters/player.py` with the following content:
```python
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
```

Our `BuilderDave` class extends the `pygame.sprite.Sprite` class. The constructor requires 2 parameters in addition to `self`. The `space` parameter is our physics space and the `pos` parameter is the initial position of our player character. Inside the constructor we need to set the image and rectangle. For now we will just set the image to the first animation frame. We also need to set the position of the rectangle to the initial position of our player character. Next we need to initialize the state of our player character. We will use a state constant, flip mode, current frame, animation frames, force vector, and jump timer to control the player state. We also need to create a physics body for our player character. Since the player character should be moved by the physics engine based on multiple forces we need to create a dynamic body. We set the initial position of the physics body to the center of the rectangle. We also need to set a velocity function to limit movement speed. The shape will be a box with mass set to 5 and friction set to 1. After we add the physics body and shape to our physics space we need to set moment to infinity. This will keep our character upright by preventing the forces acting on our character from causing it to rotate. Our `update` method requires 1 parameter other than `self`. The `dt` parameter is the delta time. Inside our `update` method we will increment the animation frame by the product of 5 and the delta time. When the current frame is equal to the number of frames in the current animation we will need to loop or stop the animation. For the stand and walk states we will loop the animation. For the jump and fall states we will stop the animation on the last frame. Next we need to set the image to the current animation frame. Afterwards we need to apply an impulse to the physics body based on the current force vector. Then we need to update the state of our player based on its current state. If the player is standing or walking and vertical velocity is greater than 2 we need to transition to the falling state. If the player is jumping we need to decrease the jump timer by the product of 5 and the delta time. Then if the jump timer is less than or equal to 0 we will transition to the fall state. Next we will set the center of the rectangle to the current position of the physics body and apply the camera transform. Our `velocity_func` method requires 4 parameters other than `self`. The `body` parameter is the physics body, the `gravity` parameter is the gravity vector, the `dampening` parameter is the dampening value, and `dt` is the delta time. Inside our `velocity_func` method we will call the default velocity update function. Aterwards we will unpack the velocity vector and build a new velocity vector by clamping the x and y values to limited ranges. The `on_hit_platform` method requires 3 parameters other than `self`. The `arbiter` parameter will be a `pymunk.Arbiter` object containing collision information, the `space` parameter will be our physics space, and the `obj` parameter will be the object passed as the `data` parameter when registering the collision callback. Inside the `on_hit_platform` method we will check if the collision normal indicates that the direction of the collision was downward to see if the player collided with the top of a platform. When the player collides with the top of a platform we need to transition to either a standing or walking state based on the current horizontal force being applied to the player. The `move_left` method requires one parameter other than `self`. The `force` parameter is optional and will force a transition to walking left if True. Inside the `move_left` method we will set horizontal force to -100. If the player state is standing or the `force` parameter is True we will change the animation to walking left and set the state to walking. If the player state is jumping or falling we will change the animation to jumping left. The `move_right` method requires one parameter other than `self`. The `force` parameter is optional and will force a transition to walking right if True. Inside the `move_right` method we will set horizontal force to 100. If the player state is standing or the `force` parameter is true we will change the animation to walking right and set the state to walking. If the player state is jumping or falling we will change the animation to jumping right. The `stop` method requires one parameter other than `self`. The `force` parameter is optional and will force a transition to the stopped state if True. Inside the `stop` method we will set horizontal force to 0. If the player state is walking or the `force` parameter is True we will change the animation to standing and set the state to standing. The `jump` method requires no parameters other than `self`. If the player state is standing or walking it will change the animation to jumping, set the state to jumping, set vertical force to -1600, and set the jump timer to 3. The `fall` method requires no parameters other than `self`. If the current player state is standing, walking, or jumping it will change the animation to falling, set the state to falling, and set vertical force to 0. Next we need to modify `HighriseHijinks/scenes/game.py` like this:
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
from characters.player import BuilderDave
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

        self.tile_layers = []
        self.dbg_layer = pygame.Surface(map_rect.size)
        self.dbg_layer.set_colorkey((0, 0, 0, 255))
        self.dbg_layer.set_alpha(128)

        self.platforms = pygame.sprite.Group()
        self.hammer = pygame.sprite.GroupSingle()
        self.player = pygame.sprite.GroupSingle()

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
        cam.center_on(*self.player.sprite.rect.center)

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
        # Update physics space
        self.space.step(dt)

        # Update sprites
        self.platforms.update(dt)
        self.hammer.update(dt)
        self.player.update(dt)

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

        # Draw debug layer
        self.dbg_layer.fill((0, 0, 0, 0))
        self.space.debug_draw(self.draw_opts)
        rect = self.dbg_layer.get_rect()
        Camera.get_active().apply(rect)
        screen.blit(self.dbg_layer, rect)
```

In the constructor of our `Game` class we need to create a sprite group for the player. When we read the spawn point from our map metadata we will create an instance of our `BuilderDave` class. We also need to assign our player collision callback to be called when the player collides with a static or moving platform. And we need to center the camera on the physics body of our player character. We rewrite our `on_event` method so it calls `move_left`, `move_right`, and `jump` when we press the A, D, or J key respectively. Additionally it will call `stop`, `stop`, or `fall` when we release the A, D, or J key respectively. Our `update` method will need to update the player sprite and center the camera on the player once per frame. Lastly, our `draw` method will need to draw the player sprite.

If we run our game at this point, we should be able to move and jump to navigate the map:
![player walk](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/07-player_walk.png?raw=true)
![player jump](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/08-player_jump.png?raw=true)
