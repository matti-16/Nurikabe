from src.lib.g2d import *
from enums.game_enums import Game_sizes, Colors

class Menu():

    DIFFICULTIES = (
    ("Easy", (150, 180, 200, 55)),
    ("Medium", (150, 255, 200, 55)),
    ("Hard", (150, 330, 200, 55)),
    )

    def __init__(self, width=Game_sizes.width.value, height=Game_sizes.height.value):
        self._width = width
        self._height = height
        self._selected = None

    @property
    def selected(self) -> str:
        return self._selected

    def reset(self):
        self._selected = None

    def _isin(self, pos: tuple[int, int], rect: tuple[int, int, int, int]) -> bool:
        x, y = pos
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def draw(self) -> str | None:
        clear_canvas()
        set_color(Colors.BLACK.value)
        draw_text("NURIKABE", (self._width // 2, 95), 48)

        if mouse_clicked():
            mouse = mouse_pos()
            for difficulty, rect in self.DIFFICULTIES:
                if self._isin(mouse, rect):
                    self._selected = difficulty
                    print(f"Diff selected: {difficulty}")

        mouse = mouse_pos()
        for difficulty, rect in self.DIFFICULTIES:
            hovered = self._isin(mouse, rect)
            
            rx, ry, rw, rh = rect

            set_color(Colors.BLUE.value if hovered or difficulty == self._selected else Colors.GRAY.value)
            draw_rect((rx, ry), (rw, rh))

            set_color(Colors.WHITE.value if hovered or difficulty == self._selected else Colors.BLACK.value)
            draw_text(difficulty, (rx + rw // 2, ry + rh // 2), 28)

        if self._selected:
            set_color(Colors.BLACK.value)
            draw_text(f"Selected: {self._selected}", (self._width // 2, 430), 22)
        
        return self._selected
