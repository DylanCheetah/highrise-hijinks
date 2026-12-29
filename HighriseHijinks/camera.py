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
