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
