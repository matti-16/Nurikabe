from enums.game_enums import Cell_type
from src import generator
from src.lib.boardgame import BoardGame
from src.lib.boardgamegui import BoardGameGui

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
            return self._message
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


# TODO Funzioni tick, write e update_buttons in BoardGameGui preimplementate (da gestire)
class NurikabeGui(BoardGameGui):
    def __init__(self, game: NurikabeGame):
        super().__init__(game)
