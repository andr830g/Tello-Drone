from enum import Enum, auto

class Action(Enum):
    TAKEOFF = auto()
    LAND = auto()
    QUIT = auto()
    FLY = auto()
    MANUAL = auto()
    TRACKING = auto()

class KeyboardAction(Enum):
    TAKEOFF = 'e'
    QUIT = 'q'
    MANUAL = 'z'
    TRACKING = 'x'