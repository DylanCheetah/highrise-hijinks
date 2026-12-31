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
