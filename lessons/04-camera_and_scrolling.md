# Lesson 04: Camera and Scrolling

Now that our title screen is complete we need to start developing the core game. Since our platformer will need the ability to scroll around the map, we will need to implement a camera system. Create `HighriseHijinks/camera.py` with the following content:
```python
"""Highrise Hijinks - Camera

A camera system for implementing map scrolling.
"""

import pygame


# Classes
# =======
class Camera(object):
    """Base class for a camera."""
    _active = None

    def __init__(self, bounds: pygame.Rect):
        self.rect = pygame.display.get_surface().get_rect()
        self.bounds = bounds

    def move(self, x: float, y: float) -> None:
        """Move this camera relative to its current position.
        
        Params:
        x - the x increment
        y - the y increment
        
        Returns:
        nothing
        """
        # Update the position of the camera rect
        self.rect.x += x
        self.rect.y += y

        # Clamp camera rect to map bounds
        self.rect.clamp_ip(self.bounds)

    def move_to(self, x: float, y: float) -> None:
        """Set the position of this camera.
        
        Params:
        x - the new x coordinate
        y - the new y coordinate
        
        Returns:
        nothing
        """
        # Set the position of the camera rect
        self.rect.x = x
        self.rect.y = y

        # Clamp camera rect to map bounds
        self.rect.clamp_ip(self.bounds)

    def center_on(self, x: float, y: float) -> None:
        """Center the camera on a given point.
        
        Params:
        x - the x coordinate of the point
        y - the y coordinate of the point
        
        Returns:
        nothing
        """
        # Set the position of the camera rect and clamp it to the map bounds
        self.rect.center = (x, y)
        self.rect.clamp_ip(self.bounds)

    def apply(self, rect: pygame.Rect) -> None:
        """Apply camera transform to a given rectangle."""
        rect.x -= self.rect.x
        rect.y -= self.rect.y

    def make_active(self) -> None:
        """Make this camera the active camera.
        
        Params:
        none
        
        Returns:
        nothing
        """
        Camera._active = self

    @staticmethod
    def get_active() -> "Camera":
        """Get the active camera.
        
        Params:
        none
        
        Returns:
        the active camera
        """
        return Camera._active
```

The constructor will set the initial camera rectangle and bounds. The `move` method will move the camera relative to its current position. The `x` parameter determines horizontal movement and the `y` parameter determines vertical movement. The final position will be clamped within the current camera bounds. The `move_to` method will move the camera to the given position. The `x` parameter determines the new x coordinate and the `y` parameter determines the new y coordinate. The final position will be clamped within the current camera bounds. The `apply` method applies a camera transform to a given rectangle. The first parameter is the rectangle to apply the transform to. The `make_active` method will make the camera active. And the `get_active` method will get the active camera. To test our camera, we will setup a simple test scene that will later be replaced with our actual game code. Create `HighriseHijinks/scenes/game.py` with the following content:
```python
"""Highrise Hijinks - Game

The main game scene.
"""

import pygame

from camera import Camera
from constants import *
from scene import Scene
import res_mgr


# Classes
# =======
class Game(Scene):
    def __init__(self):
        # Load images
        self.hammer = res_mgr.load_image("images/GoldenHammer.png")

        # Create main camera
        bounds = pygame.display.get_surface().get_rect()
        bounds.w *= 2
        bounds.h *= 2
        Camera(bounds).make_active()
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

    def draw(self, screen: pygame.Surface) -> None:
        # Get the map rectangle
        map_rect = Camera.get_active().bounds

        # Calculate the rectangle for each hammer so that there will be
        # a hammer in each corner of the map and at each midpoint.
        hammers = []

        rect = self.hammer.get_rect()
        rect.topleft = map_rect.topleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.topright = map_rect.topright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.bottomleft = map_rect.bottomleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.bottomright = map_rect.bottomright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midtop = map_rect.midtop
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midbottom = map_rect.midbottom
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midleft = map_rect.midleft
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        rect.midright = map_rect.midright
        Camera.get_active().apply(rect)
        hammers.append((self.hammer, rect.copy()))

        # Draw all hammers
        screen.blits(hammers)
```

In the constructor of our `Game` class we load the hammer image and setup the main camera. To test our camera we will set the camera bounds to a rectangle twice as large as our display surface. The camera increment will determine the speed and direction of the camera movement. The `on_event` method will update the x and y properties of our camera increment based on which keys are pressed. For example, when we press the A key the x property of our camera increment will be set to -1 and when we release the A key the x property of our camera increment will be set to 0. The `update` method will move the camera by the product of the camera increment and delta time. And the `draw` method will draw one hammer in each corner of the camera bounds as well as one at each midpoint. For this purpose we will put surface/rect pairs into a list and pass it to the `blits` method of our display surface. Lastly, we need to modify `HighriseHijinks/scenes/title_screen.py` like this:
```python
"""Highrise Hijinks - Title Screen

The title screen for the game.
"""

import pygame

from constants import *
import res_mgr
from scenes.game import Game
from scene import Scene


# Classes
# =======
class TitleScreen(Scene):
    def __init__(self):
        # Load fonts
        self.large_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf", 
            TEXT_SIZE_LARGE
        )
        self.med_font = res_mgr.load_font(
            "fonts/PixelOperatorMono.ttf", 
            TEXT_SIZE_MEDIUM
        )

        # Load images
        self.dave = res_mgr.load_anim("images/BuilderDave.png", (32, 64))[5]
        self.dave = pygame.transform.scale_by(self.dave, (2, 2))

        self.hammer = res_mgr.load_image("images/GoldenHammer.png")
        self.hammer = pygame.transform.scale_by(self.hammer, (2, 2))

        # Pre-render text
        self.title = self.large_font.render(
            "Highrise Hijinks", 
            False, 
            TEXT_COLOR_WHITE
        )
        self.hint_text = self.med_font.render(
            "Click or Press Any Key to Start",
            False,
            TEXT_COLOR_WHITE
        )

        # Set initial hint text alpha and alpha increment
        self.hint_alpha = 255
        self.hint_alpha_inc = -200

    def on_event(self, event: pygame.event.Event) -> None:
        # Start the game when a mouse button or key is pressed
        if (event.type == pygame.MOUSEBUTTONDOWN or
            event.type == pygame.KEYDOWN):
            Game().make_active()

    def update(self, dt: float) -> None:
        # Update hint text alpha
        self.hint_alpha += self.hint_alpha_inc * dt

        if self.hint_alpha < 0 or self.hint_alpha > 255:
            self.hint_alpha_inc = -self.hint_alpha_inc
            self.hint_alpha = pygame.math.clamp(self.hint_alpha, 0, 255)

        self.hint_text.set_alpha(int(self.hint_alpha))

    def draw(self, screen: pygame.Surface) -> None:
        # Get screen rect
        screen_rect = screen.get_rect()

        # Draw main title
        rect = self.title.get_rect()
        rect.midtop = screen_rect.midtop
        rect.y += 16
        screen.blit(self.title, rect)

        # Draw hint text
        rect = self.hint_text.get_rect()
        rect.midbottom = screen_rect.midbottom
        rect.y -= 16
        screen.blit(self.hint_text, rect)

        # Calculate Dave and hammer rects
        rect = self.dave.get_rect()
        rect.center = screen_rect.center

        rect2 = self.hammer.get_rect()
        rect2.midbottom = rect.topright
        rect2.x -= 8
        rect2.y += 32

        # Draw hammer and Dave
        screen.blit(self.hammer, rect2)
        screen.blit(self.dave, rect)
```

Now we should be able to start the game by clicking or pressing a key. If we run our game at this point we should see the following:
![camera test](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/03-camera_test.png?raw=true)

We can also be able to move the camera by pressing the W, A, S, and D keys.
