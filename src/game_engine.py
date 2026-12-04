from enums.game_enums import Cell_type, Game_sizes, Colors
from src import generator
from src.lib.boardgame import BoardGame
from src.lib.boardgamegui import BoardGameGui
from src.lib.g2d import *
from src.menu import Menu

LEVELS = {
    "Easy": {"size": 5, "numbers": [1, 2, 3], "seconds": 2},
    "Medium": {"size": 7, "numbers": [1, 2, 3, 4, 5], "seconds": 3},
    "Hard": {"size": 10, "numbers": [1, 2, 3, 4, 5, 6], "seconds": 0},
}


class NurikabeGame(BoardGame):
    """Logica di gioco Nurikabe che implementa l'interfaccia BoardGame."""

    def __init__(self, difficulty: str = "Easy"):
        self._score = 0
        self._difficulty = difficulty
        self._clues: list[list[int]] = []
        self._solution: set[tuple[int, int]] = set()
        self._state: list[list[int]] = []
        self._solved = False
        self._shown = False
        self._message = ""
        self.start(difficulty)

    def start(self, difficulty: str | None = None):
        if difficulty is not None:
            self._difficulty = difficulty
        cfg = LEVELS[self._difficulty]
        self._clues, self._solution = generator.generate(
            cfg["size"], cfg["numbers"], cfg["seconds"]
        )
        n = len(self._clues)
        self._state = [[Cell_type.MPT.value] * n for _ in range(n)]
        self._solved = False
        self._shown = False
        self._message = ""

    def cols(self) -> int:
        return len(self._clues)

    def rows(self) -> int:
        return len(self._clues)

    def play(self, x: int, y: int, action: str):
        if action == "new":
            self.start()
            return
        if self._solved or self._shown:
            return
        if action == "check":
            self._message = self.check()
            self._solved = self._message == ""
            if self._solved:
                self._score += 2
            else:
                self._score -= 1
            return
        if action == "solution":
            self.show_solution()
            self._shown = True
            self._score -= 2
            self._message = "Solution shown (-2)"
            return

        if not (0 <= x < self.cols() and 0 <= y < self.rows()):
            return
        if self._clues[y][x] != 0:
            return

        if action == "":
            self._state[y][x] = (self._state[y][x] + 1) % 3
            self._message = ""
        elif action == "flag":
            self._state[y][x] = (
                Cell_type.MPT.value
                if self._state[y][x] == Cell_type.DOT.value
                else Cell_type.DOT.value
            )
            self._message = ""

    def read(self, x: int, y: int) -> str:
        if self._clues[y][x] > 0:
            return str(self._clues[y][x])
        cell = self._state[y][x]
        if cell == Cell_type.SEA.value:
            return "#"
        if cell == Cell_type.DOT.value:
            return "!"
        return ""

    def finished(self) -> bool:
        return self._solved

    def status(self) -> str:
        if self._solved:
            return f"Correct! You solved the puzzle (+2) | Score: {self._score}"
        if self._shown:
            return f"Solution shown (-2) | Score: {self._score}"
        if self._message:
            return f"{self._message} (-1) | Score: {self._score}"
        return f"{self._difficulty} - Score: {self._score}"

    def show_solution(self):
        n = len(self._clues)
        for r in range(n):
            for c in range(n):
                self._state[r][c] = (
                    Cell_type.DOT.value if (r, c) in self._solution
                    else Cell_type.SEA.value
                )

    def _neighbors(self, r: int, c: int):
        n = len(self._clues)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < n and 0 <= cc < n:
                yield rr, cc

    def _region(self, start_cell: tuple[int, int], cells: set[tuple[int, int]]):
        seen = {start_cell}  #set per le viste
        stack = [start_cell] #tpla per quelle da visitare
        while stack:
            r, c = stack.pop()
            for q in self._neighbors(r, c):
                if q in cells and q not in seen:
                    seen.add(q)
                    stack.append(q)
        return seen

    def check(self) -> str:
        n = len(self._clues)
        sea = {
            (r, c)
            for r in range(n)
            for c in range(n)
            if self._state[r][c] == Cell_type.SEA.value
        }
        land = {(r, c) for r in range(n) for c in range(n) if (r, c) not in sea}

        if not sea:
            return "You haven't shaded any sea cells"
        if self._region(next(iter(sea)), sea) != sea:
            return "The sea is not all connected"
        for r in range(n - 1):
            for c in range(n - 1):
                if {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)} <= sea:
                    return "There is a 2x2 block of sea"
        remaining = set(land)
        while remaining:
            island = self._region(next(iter(remaining)), land)
            remaining -= island
            numbers = [self._clues[r][c] for r, c in island if self._clues[r][c] > 0]
            if len(numbers) == 0:
                return "There is an island without a number"
            if len(numbers) > 1:
                return "There is an island with more than one number"
            if numbers[0] != len(island):
                return f"The island of {numbers[0]} has {len(island)} cells"
        return ""


class NurikabeGui(BoardGameGui):
    def __init__(self, game: NurikabeGame):
        self._menu = Menu()
        super().__init__(game, annots={"#": (Colors.BLACK.value, 0), "!": (Colors.BLACK.value, 2)})

    def update_buttons(self, last_move=None):
        width, height = Game_sizes.width.value, Game_sizes.height.value
        header, footer = Game_sizes.header.value, Game_sizes.footer.value
        cols, rows = self._game.cols(), self._game.rows()

        clear_canvas(Colors.BLACK.value)
        set_color(Colors.WHITE.value)
        draw_rect((0, 0), (width, header))
        draw_rect((0, header + height), (width, footer))

        for y in range(rows):
            for x in range(cols):
                self.write(self._game.read(x, y), (x, y))

        status = self._game.status()
        set_color(Colors.BLACK.value)
        status_size = int(min(20, 1.5 * width / max(1, len(status))))
        draw_text(status, (width / 2, header / 2), status_size)

        legend_y = header + height + footer / 2
        legend = ("N: nuovo puzzle", "ESC: menu principale", "INVIO: invia soluzione")
        for index, text in enumerate(legend):
            draw_text(text, (width * (index + 0.5) / len(legend), legend_y), 12)

    def write(self, text, pos, cols=1):
        cell_height = Game_sizes.height.value // self._game.rows()
        cell_width = Game_sizes.width.value // self._game.cols()

        x, y = pos        
        set_color(Colors.WHITE.value)
        draw_rect(
            (x * cell_width + 1, Game_sizes.header.value + y * cell_height + 1),
            (cols * cell_width - 2, cell_height - 2),
        )
        
        last = text[-1:]
        if cols == 1 and last in self._annots:
            text = text[:-1]
            if last == "#":
                set_color(Colors.BLACK.value)
                draw_rect(
                    (x * cell_width + 1, Game_sizes.header.value + y * cell_height + 1),
                    (cell_width - 2, cell_height - 2),
                )
            else:
                color, stroke = self._annots[last]
                set_color(color, stroke)
                draw_circle(
                    (
                        x * cell_width + cell_width / 2,
                        Game_sizes.header.value + y * cell_height + cell_width / 2,
                    ),
                    min(cell_width, cell_height) / 2 - 2,
                )
        
        chars = max(1, len(text))
        fsize = min(0.75 * cell_height, 1.5 * cols * cell_width / chars)
        center = (
            x * cell_width + cols * cell_width / 2,
            Game_sizes.header.value + y * cell_height + cell_height / 2,
        )
        set_color(Colors.BLACK.value)
        draw_text(text, center, fsize)

    def tick(self):
        if self._menu.selected is None:
            clear_canvas(Colors.WHITE.value)
            difficulty = self._menu.draw()
            if difficulty is not None:
                self._game.start(difficulty)
                self.update_buttons()
                return
        else:
            if key_pressed("n"):
                self._game.play(0, 0, "new")
                self.update_buttons()
            if key_pressed("v"):
                self._game.play(0, 0, "solution")
                self.update_buttons()
            if key_pressed("Enter") or key_pressed("c"):
                self._game.play(0, 0, "check")
                self.update_buttons()

            game = self._game
            mouse_x, mouse_y = mouse_pos()
            
            x = mouse_x * game.cols() // Game_sizes.width.value
            board_y = mouse_y - Game_sizes.header.value
            y = board_y * game.rows() // Game_sizes.height.value
            released = set(previous_keys()) - set(current_keys())
            if game.finished():
                # TODO implementare alert "retry? (30s)"
                return
            if "Escape" in released:  # "Escape" key released
                self._menu.reset()
                return
            
            for k, v in self._actions.items():
                if k in released and 0 <= x < game.cols() and 0 <= y < game.rows():
                   game.play(x, y, v)
                   self.update_buttons((x, y))

