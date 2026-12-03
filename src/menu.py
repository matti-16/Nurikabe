from src.lib import g2d
from src.lib.polar import Point
from src.enums import Canvas, Color, Difficulty


class Menu:
    def __init__(self, width: int = Canvas.WIDTH, height: int = Canvas.HEIGHT):
        self._selected = None
        self._width = width
        self._height = height

    @property
    def get_selected_difficulty(self) -> Difficulty | None:
        return self._selected

    def reset(self) -> None:
        self._selected = None

    def _is_in_bounds(self, pos: tuple[int, int], rect: tuple[int, int, int, int]) -> bool:
        x, y = pos
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def _draw_title(
        self,
        title_pos: Point | None = None,
        title_text: str = "NURIKABE",
        text_size: int = 48,
    ) -> None:
        if title_pos is None:
            title_pos = (self._width // 2, 95)
        g2d.set_color(Color.BLACK)
        g2d.draw_text(title_text, title_pos, text_size)

    def draw(self) -> Difficulty | None:
        g2d.clear_canvas(Color.WHITE)
        self._draw_title()

        mouse = g2d.mouse_pos()
        if g2d.mouse_clicked():
            for difficulty in Difficulty:
                if self._is_in_bounds(mouse, difficulty.rect):
                    self._selected = difficulty
                    print(f"Difficulty selected: {self._selected}")

        for difficulty in Difficulty:
            rect = difficulty.rect
            hovered = self._is_in_bounds(mouse, rect)
            g2d.set_color(Color.BLUE if hovered or difficulty == self._selected else Color.GRAY)
            g2d.draw_rect((rect[0], rect[1]), (rect[2], rect[3]))

            g2d.set_color(Color.WHITE if hovered or difficulty == self._selected else Color.BLACK)
            g2d.draw_text(
                difficulty,
                (rect[0] + rect[2] // 2, rect[1] + rect[3] // 2),
                28,
            )

        if self._selected is not None:
            g2d.set_color(Color.BLACK)
            g2d.draw_text(f"Selezionato: {self._selected}", (self._width // 2, 430), 22)

        return self._selected
