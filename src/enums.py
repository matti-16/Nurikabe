from enum import Enum, IntEnum, StrEnum


class Canvas(IntEnum):
    WIDTH = 500
    HEIGHT = 500


class Color(tuple, Enum):
    WHITE = (255, 255, 255)
    BLACK = (30, 30, 30)
    GRAY = (220, 220, 220)
    GREEN = (40, 150, 70)
    RED = (200, 50, 50)
    BLUE = (70, 130, 180)


class CellState(IntEnum):
    UNKNOWN = 0
    SEA = 1
    DOT = 2


class LevelButton(tuple, Enum):
    SUBMIT = (85, 418, 150, 40)      # x, y, larghezza, altezza
    SOLUTION = (265, 418, 150, 40)


class Difficulty(StrEnum):
    def __new__(
        cls,
        label: str,
        rect: tuple[int, int, int, int],
        size: int,
        numbers: tuple[int, ...],
        seconds: int,
    ):
        obj = str.__new__(cls, label)
        obj._value_ = label
        obj.rect = rect
        obj.size = size
        obj.numbers = list(numbers)
        obj.seconds = seconds
        return obj

    EASY = ("Easy", (150, 180, 200, 55), 5, (1, 2, 3), 2)
    MEDIUM = ("Medium", (150, 255, 200, 55), 7, (1, 2, 3, 4, 5), 3)
    HARD = ("Hard", (150, 330, 200, 55), 10, (1, 2, 3, 4, 5, 6), 0)
