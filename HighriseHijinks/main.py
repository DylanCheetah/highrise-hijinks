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
        dt = clock.tick(TARGET_FPS)


# Entrypoint
# ==========
if __name__ == "__main__":
    main()
