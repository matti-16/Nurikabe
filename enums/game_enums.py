from enum import Enum

class Game_sizes(Enum):
    width = 500
    height = 500
    header = 40
    footer = 40
    size = (500, 580)

class Colors(Enum):
    WHITE = (255, 255, 255)
    BLACK = (30, 30, 30)
    GRAY = (220, 220, 220)
    GREEN = (40, 150, 70)
    RED = (200, 50, 50)
    BLUE = (70, 130, 180)

class Btn_sizes(Enum): # x, y, l, h
    SUBMIT = (85, 418, 150, 40)
    SOLUTION = (265, 418, 150, 40)

class Cell_type(Enum):
    MPT = 0
    SEA = 1
    DOT = 2