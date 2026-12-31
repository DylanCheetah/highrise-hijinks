# Lesson 03: Title Screen

Now that we have setup the basic structure of our project, let's create the title screen for our game. The first thing we will need is a resource manager. Our resource manager will handle loading the resources used by our game. Create `HighriseHijinks/res_mgr.py` with the following content:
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
```

The `load_font` function will load a font. The `filename` parameter is the name of the font file to load and the `size` parameter is the size of the font to load. The return value will be a font object. The `load_image` function will load an image. The `filename` parameter is the name of the image file to load. The return value will be a surface object. The `load_anim` function will load a spritesheet animation. The `filename` parameter is the name of the spritesheet image to load and the `frame_size` parameter is the size of each animation frame. The return value is a list of animation frames. Notice that all 3 functions are decorated with `functools.cache`. The `functools.cache` decorator will cache the return value produced by each set of given parameters. Doing this will speed up subsequent function calls when we pass the same parameters. Next we need to create a scene base class. Create `HighriseHijinks/scene.py` with the following content:
```python
"""Highrise Hijinks - Scene

Base class for a scene.
"""

import pygame


# Classes
# =======
class Scene(object):
    """Base class for a scene.
    
    To create a scene, extend this class and define a constructor which loads
    the resources needed by the scene. If the scene changes any global game
    states you may need to also define a destructor which restores the previous
    game states. The `on_event`, `update`, and `draw` methods also need to be
    overriden in derived classes.
    """
    _active = None

    def on_event(self, event: pygame.event.Event) -> None:
        """Event handler callback.
        
        Params:
        event - the event to handle
        
        Returns:
        nothing
        """
        pass

    def update(self, dt: float) -> None:
        """Update all objects in the scene.
        
        Params:
        dt - the delta time
        
        Returns:
        nothing
        """
        pass

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the scene to the given display surface.
        
        Params:
        screen - the display surface to draw to
        
        Returns:
        nothing
        """
        pass

    def make_active(self) -> None:
        """Make this scene active.
        
        Params:
        none
        
        Returns:
        nothing
        """
        Scene._active = self

    @staticmethod
    def get_active() -> "Scene":
        """Get the active scene.
        
        Params:
        none
        
        Returns:
        nothing
        """
        return Scene._active
```

Next we need to define some constants which will be used by multiple parts of our game. Create `HighriseHijinks/constants.py` with the following content:
```python
"""Highrise Hijinks - Constants

Constants used by multiple parts of the game.
"""

# Text Attribute Constants
TEXT_SIZE_LARGE = 48
TEXT_SIZE_MEDIUM = 24
TEXT_COLOR_WHITE = (255, 255, 255, 255)

# Collision Type Constants
COL_TYPE_ENVIRONMENT     = 0
COL_TYPE_MOVING_PLATFORM = 1
COL_TYPE_GOLDEN_HAMMER   = 2
COL_TYPE_BUILDER_DAVE    = 3
COL_TYPE_PIGEON          = 4
COL_TYPE_POOP            = 5

# Frame Size Constants
FRAME_SIZE_SQUARE = (32, 32)
FRAME_SIZE_TALL   = (32, 64)

# Animation Constants
ANIM_PLAYER_STAND = (6, 8)
ANIM_PLAYER_WALK  = (0, 4)
ANIM_PLAYER_JUMP  = (4, 6)
ANIM_PLAYER_FALL  = ANIM_PLAYER_JUMP

ANIM_PIGEON_FLY   = (0, 2)

# Player State Constants
PLAYER_STATE_STAND = 0
PLAYER_STATE_WALK  = 1
PLAYER_STATE_JUMP  = 2
PLAYER_STATE_FALL  = 3
```

Now we need to create a `scenes` folder inside our `HighriseHijinks` folder. Afterwards, we can create
`HighriseHijinks/scenes/title_screen.py` with the following content:
```python
"""Highrise Hijinks - Title Screen

The title screen for the game.
"""

import pygame

from constants import *
import res_mgr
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
        pass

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

The constructor of our `TitleScreen` class will load the fonts and images we need. We use the `pygame.transform.scale_by` method to scale Dave and the hammer up some. We also pre-render our title and hint text to improve performance. And we also need to set the initial alpha of our hint text as well as the increment we will use to blink our hint text. The `update` method of our `TitleScreen` class will increment the hint text alpha by the product of the hint text alpha increment and delta time. If the resulting hint text alpha value is outside the 0-255 range it will then invert the alpha increment and clamp the hint text alpha to the 0-255 range. Afterwards it will set the alpha value of the hint text surface. The `draw` method of our `TitleScreen` class will first get the screen rectangle. Then it will calculate the correct position for the title text and draw it. Afterwards, it will do the same for the hint text, Dave sprite, and hammer sprite. Next we need to modify `HighriseHijinks/main.py` like this:
```python
"""Highrise Hijinks

A simple platforming game made with pygame-ce, pymunk, and pytmx.
"""

import pygame

from scene import Scene
from scenes.title_screen import TitleScreen


# Constants
# =========
WINDOW_TITLE = "Highrise Hijinks"
WINDOW_SIZE = (800, 600)
CLEAR_COLOR = (0, 0, 0, 0)
TARGET_FPS = 60


# Functions
# =========
def main() -> None:
    # Initialize
    pygame.init()

    pygame.display.set_caption(WINDOW_TITLE)
    screen = pygame.display.set_mode(WINDOW_SIZE)
    clock = pygame.time.Clock()
    dt = 0

    TitleScreen().make_active()

    # Main Loop
    while True:
        # Process events
        for event in pygame.event.get():
            # Quit?
            if event.type == pygame.QUIT:
                return

            # Pass event to scene event handler callback
            Scene.get_active().on_event(event)

        # Clear the screen
        screen.fill(CLEAR_COLOR)

        # Update and draw the active scene
        Scene.get_active().update(dt)
        Scene.get_active().draw(screen)

        # Swap buffers
        pygame.display.flip()

        # Cap framerate at 60 FPS
        dt = clock.tick(TARGET_FPS) / 1000


# Entrypoint
# ==========
if __name__ == "__main__":
    main()
```

In our main function we will need to create an instance of our `TitleScreen` class and make it the active scene before entering the main loop. In our event handling loop we need to pass each pending event to the `on_event` method of the active scene. And after we clear the window we need to call the `update` and `draw` methods of the active scene.

If we run our game at this point we should see this:
![title screen](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/02-title_screen.png?raw=true)
