from src.lib import g2d as g
from src.enums import Canvas, CellState, Color, Difficulty, LevelButton
from src.generator import Generator


class Level:
    def __init__(self, width: int = Canvas.WIDTH, height: int = Canvas.HEIGHT) -> None:
        self._width = width
        self._height = height
        self._current: Difficulty | str | None = None
        self._clues: list[list[int]] | None = None
        self._state: list[list[CellState]] | None = None
        self._solution: set[tuple[int, int]] | None = None
        self._solved: bool = False
        self._shown: bool = False
        self._score: int = 0
        self._message: str = ""

    @property
    def score(self) -> int:
        return self._score

    @property
    def solved(self) -> bool:
        return self._solved

    @property
    def shown(self) -> bool:
        return self._shown

    def reset(self) -> None:
        self._current = None
        self._clues = None
        self._state = None
        self._solution = None
        self._solved = False
        self._shown = False
        self._message = ""

    def start(self, difficulty: Difficulty | str) -> None:
        self._current = difficulty
        cfg = Difficulty(difficulty)
        self._clues, self._solution = Generator(
            cfg.size, cfg.numbers, cfg.seconds
        ).generate()
        n = len(self._clues)
        self._state = [[CellState.UNKNOWN] * n for _ in range(n)]
        self._solved = False
        self._shown = False
        self._message = ""

    def show_solution(self) -> None:
        if self._clues is None or self._state is None or self._solution is None:
            return
        n = len(self._clues)
        for r in range(n):
            for c in range(n):
                self._state[r][c] = (
                    CellState.DOT if (r, c) in self._solution else CellState.SEA
                )

    def _contains(
        self, pos: tuple[int, int], rect: tuple[int, int, int, int]
    ) -> bool:
        x, y = pos
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def _neighbors(self, r: int, c: int, n: int):
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < n and 0 <= cc < n:
                yield rr, cc

    def _region(
        self, start_cell: tuple[int, int], cells: set[tuple[int, int]], n: int
    ) -> set[tuple[int, int]]:
        seen = {start_cell}
        stack = [start_cell]
        while stack:
            r, c = stack.pop()
            for q in self._neighbors(r, c, n):
                if q in cells and q not in seen:
                    seen.add(q)
                    stack.append(q)
        return seen

    def check(self) -> str:
        if self._clues is None or self._state is None:
            return "Level not started"
        n = len(self._clues)
        sea = {
            (r, c)
            for r in range(n)
            for c in range(n)
            if self._state[r][c] == CellState.SEA
        }
        land = {(r, c) for r in range(n) for c in range(n) if (r, c) not in sea}

        if not sea:
            return "You haven't shaded any sea cells"
        if self._region(next(iter(sea)), sea, n) != sea:
            return "The sea is not all connected"
        for r in range(n - 1):
            for c in range(n - 1):
                if {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)} <= sea:
                    return "There is a 2x2 block of sea"
        remaining = set(land)
        while remaining:
            island = self._region(next(iter(remaining)), land, n)
            remaining -= island
            numbers = [self._clues[r][c] for r, c in island if self._clues[r][c] > 0]
            if len(numbers) == 0:
                return "There is an island without a number"
            if len(numbers) > 1:
                return "There is an island with more than one number"
            if numbers[0] != len(island):
                return f"The island of {numbers[0]} has {len(island)} cells"
        return ""

    def _draw_button(
        self,
        text: str,
        rect: tuple[int, int, int, int],
        mouse: tuple[int, int],
        active: bool,
    ) -> None:
        x, y, w, h = rect
        hovered = active and self._contains(mouse, rect)
        g.set_color(Color.BLUE if hovered else Color.GRAY)
        g.draw_rect((x, y), (w, h))
        g.set_color(Color.BLACK, 2)
        g.draw_rect((x, y), (w, h))
        g.set_color(Color.WHITE if hovered else Color.BLACK)
        g.draw_text(text, (x + w // 2, y + h // 2), 22)

    def draw(
        self,
        difficulty: Difficulty | str,
        width: int | None = None,
        height: int | None = None,
    ) -> None:
        w = self._width if width is None else width
        h = self._height if height is None else height

        if self._current != difficulty or g.key_pressed("n"):
            self.start(difficulty)

        assert self._clues is not None and self._state is not None
        n = len(self._clues)
        cell = min(w - 40, h - 165) // n
        start_x = (w - n * cell) // 2
        start_y = 70

        mouse = g.mouse_pos()
        col, row = (mouse[0] - start_x) // cell, (mouse[1] - start_y) // cell
        on_cell = 0 <= row < n and 0 <= col < n and self._clues[row][col] == 0

        if not self._solved and not self._shown:
            # sinistro: vuoto -> mare -> puntino, destro: puntino
            if on_cell and g.mouse_clicked():
                self._state[row][col] = CellState(
                    (self._state[row][col] + 1) % len(CellState)
                )
                self._message = ""
            elif on_cell and g.mouse_right_clicked():
                self._state[row][col] = (
                    CellState.UNKNOWN
                    if self._state[row][col] == CellState.DOT
                    else CellState.DOT
                )
                self._message = ""
            elif self._contains(mouse, LevelButton.SUBMIT) and g.mouse_clicked():
                self._message = self.check()
                self._solved = self._message == ""
                if self._solved:
                    self._score += 2
            elif self._contains(mouse, LevelButton.SOLUTION) and g.mouse_clicked():
                self.show_solution()
                self._shown = True
                self._score -= 2

        g.clear_canvas(Color.WHITE)
        g.set_color(Color.BLACK)
        g.draw_text(f"{difficulty} - {n}x{n}", (w // 2, 35), 32)
        g.draw_text(f"Score: {self._score}", (w - 60, 35), 20)

        for r in range(n):
            for c in range(n):
                x, y = start_x + c * cell, start_y + r * cell
                g.set_color(
                    Color.BLACK
                    if self._state[r][c] == CellState.SEA
                    else Color.GRAY
                )
                g.draw_rect((x, y), (cell, cell))
                g.set_color(Color.BLACK, 2)
                g.draw_rect((x, y), (cell, cell))
                if self._clues[r][c] > 0:
                    g.draw_text(
                        str(self._clues[r][c]),
                        (x + cell // 2, y + cell // 2),
                        cell * 2 // 3,
                    )
                elif self._state[r][c] == CellState.DOT:
                    g.draw_circle((x + cell // 2, y + cell // 2), cell // 10)

        active = not self._solved and not self._shown
        self._draw_button("Check", LevelButton.SUBMIT, mouse, active)
        self._draw_button("View solution", LevelButton.SOLUTION, mouse, active)

        if self._shown:
            g.set_color(Color.BLUE)
            g.draw_text(
                "Solution shown (-2) - N: new puzzle", (w // 2, h - 22), 22
            )
        elif self._solved:
            g.set_color(Color.GREEN)
            g.draw_text(
                "Correct! You solved the puzzle (+2)", (w // 2, h - 22), 22
            )
        elif self._message:
            g.set_color(Color.RED)
            g.draw_text(self._message, (w // 2, h - 22), 22)
        else:
            g.set_color(Color.BLACK)
            g.draw_text("N: new puzzle - Esc: menu", (w // 2, h - 22), 20)
