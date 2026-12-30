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
