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
