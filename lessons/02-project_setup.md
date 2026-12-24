# Lesson 02: Project Setup

After we have installed the tools we need, we can setup the structure for our project. First, create a folder for your project. I will be naming mine `highrise-hijinks`. Then open your project folder inside Visual Studio Code. Next create an inner folder called `HighriseHijinks` inside your project folder. Then, create `fonts`, `images`, `maps`, and `tilesets` folders in `HighriseHijinks`. The `fonts` folder will contain the fonts we need, the `images` folder will contain the images we need, the `tilesets` folder will contain the sets of tiles we will use for our maps, and the `maps` folder will contain our maps. For simplicity, I have prepared a zip file you can download from https://github.com/DylanCheetah/highrise-hijinks/blob/dffa3e25fdaec4fcc923bf39437247ef8b581f16/HighriseHijinks.zip and extract into your project folder. After you have extracted the zip file, your project structure should look like this:
```
highrise-hijinks/
    HighriseHijinks/
        fonts/
            PixelOperatorMono.ttf
        images/
            BuilderDave.png
            GoldenHammer.png
            Overworld.png
            Overworld.png.clip
            Overworld.xcf
            Pidgeon.png
            Poop.png
            SteelTubingPlatform.png
        maps/
            HighriseCity.tmx
        tilesets/
            Objects.tsx
            Overworld.tsx
            Platforms.tsx
        HighriseHijinks.tiled-project
        HighriseHijinks.tiled-session
```

Next we need to create a Python virtual environment and install the packages we need into it. Click Terminal > New Terminal to open a new terminal. Then execute the following command to create a Python virtual environment:
```sh
python -m venv venv
```

Next, close the terminal and open a new one to activate the virtual environment. Then create `requirements.txt` with the following content:
```
pygame-ce
pymunk
pytmx
```

And now we can execute the following command to install the packages we need:
```sh
pip install -r requirements.txt
```

Next we need to create `HighriseHijinks/main.py` with the following content:
```python
"""Highrise Hijinks

A simple platforming game made with pygame-ce, pymunk, and pytmx.
"""

import pygame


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

    # Main Loop
    while True:
        # Process events
        for event in pygame.event.get():
            # Quit?
            if event.type == pygame.QUIT:
                return

        # Clear the screen
        screen.fill(CLEAR_COLOR)

        # Swap buffers
        pygame.display.flip()

        # Cap framerate at 60 FPS
        dt = clock.tick(TARGET_FPS) / 1000


# Entrypoint
# ==========
if __name__ == "__main__":
    main()
```

Our `main` function will initialize pygame-ce, set the window title, create a window, create a clock, and then set the delta time to 0. The main loop will process each pending event, clear the window, swap the front and back buffers, and cap the framerate at 60 FPS. If the window is closed, the main function will return and end the game. We can test our game by executing the following commands:
```sh
cd HighriseHijinks
python main.py
```

At this point, we should see this:
![project setup](https://github.com/DylanCheetah/highrise-hijinks/blob/main/lessons/screenshots/01-project_setup.png?raw=true)
