import random
import time

Cell = tuple[int, int]


class Generator:
    def __init__(
        self,
        size: int,
        numbers: list[int] | tuple[int, ...],
        seconds: float = 3.0,
    ) -> None:
        self._size = size
        self._numbers = list(numbers)
        self._seconds = seconds
        self._all_cells: set[Cell] = {
            (r, c) for r in range(size) for c in range(size)
        }
        self._squares: list[set[Cell]] = [
            {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)}
            for r in range(size - 1)
            for c in range(size - 1)
        ]

    def _neighbors(self, r: int, c: int):
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < self._size and 0 <= cc < self._size:
                yield rr, cc

    def _connected(self, cells: set[Cell]) -> bool:
        if not cells:
            return False
        first = next(iter(cells))
        seen, stack = {first}, [first]
        while stack:
            r, c = stack.pop()
            for q in self._neighbors(r, c):
                if q in cells and q not in seen:
                    seen.add(q)
                    stack.append(q)
        return len(seen) == len(cells)

    def _connected_within(self, targets: set[Cell], allowed: set[Cell]) -> bool:
        first = next(iter(targets))
        seen, stack = {first}, [first]
        while stack:
            r, c = stack.pop()
            for q in self._neighbors(r, c):
                if q in allowed and q not in seen:
                    seen.add(q)
                    stack.append(q)
        return targets <= seen

    def _pool_cells(self, sea: set[Cell]) -> set[Cell]:
        cells: set[Cell] = set()
        for square in self._squares:
            if square <= sea:
                cells |= square
        return cells

    def _has_pool(self, sea: set[Cell]) -> bool:
        return any(square <= sea for square in self._squares)

    def _try_island(self, start: Cell, land: set[Cell]) -> set[Cell] | None:
        if start in land or any(q in land for q in self._neighbors(*start)):
            return None
        size = random.choice(self._numbers)
        shape = {start}
        while len(shape) < size:
            options = [
                q
                for p in shape
                for q in self._neighbors(*p)
                if q not in shape
                and not any(x in land for x in self._neighbors(*q))
            ]
            if not options:
                break
            shape.add(random.choice(options))
        if len(shape) not in self._numbers:
            return None
        if not self._connected(self._all_cells - land - shape):
            return None
        return shape

    def _grow_island(
        self, cell: Cell, islands: list[set[Cell]], land: set[Cell]
    ) -> None:
        touching = [
            isl
            for isl in islands
            if any(q in isl for q in self._neighbors(*cell))
        ]
        if len(touching) != 1:
            return
        isl = touching[0]
        if len(isl) + 1 not in self._numbers:
            return
        if not self._connected(self._all_cells - land - {cell}):
            return
        isl.add(cell)
        land.add(cell)

    def _random_solution(self) -> list[set[Cell]]:
        # isole sparse a caso, poi si rompono i quadrati 2x2 di mare rimasti
        n = self._size
        while True:
            land: set[Cell] = set()
            islands: list[set[Cell]] = []
            order = list(self._all_cells)
            random.shuffle(order)
            for start in order[: n * n // 3]:
                shape = self._try_island(start, land)
                if shape:
                    land |= shape
                    islands.append(shape)
            for _ in range(300):
                pools = self._pool_cells(self._all_cells - land)
                if not pools:
                    return islands
                cell = random.choice(sorted(pools))
                shape = self._try_island(cell, land)
                if shape:
                    land |= shape
                    islands.append(shape)
                else:
                    self._grow_island(cell, islands, land)

    def _island_shapes(
        self, clue: Cell, size: int, forbidden: set[Cell]
    ) -> list[frozenset[Cell]]:
        result: set[frozenset[Cell]] = set()
        stack = [frozenset([clue])]
        seen: set[frozenset[Cell]] = set()
        while stack:
            shape = stack.pop()
            if len(shape) == size:
                result.add(shape)
                continue
            for p in shape:
                for q in self._neighbors(*p):
                    if q not in shape and q not in forbidden:
                        bigger = shape | {q}
                        if bigger not in seen:
                            seen.add(bigger)
                            stack.append(bigger)
        return list(result)

    def _count_solutions(
        self, clues: dict[Cell, int], deadline: float
    ) -> list[frozenset[Cell]]:
        # backtracking: si ferma appena trova 2 soluzioni
        clue_cells = set(clues)
        options: dict[Cell, list[frozenset[Cell]]] = {}
        for cell, size in clues.items():
            forbidden: set[Cell] = set()
            for other in clue_cells - {cell}:
                forbidden |= {other, *self._neighbors(*other)}
            options[cell] = self._island_shapes(cell, size, forbidden)

        found: list[frozenset[Cell]] = []

        def place(
            todo: frozenset[Cell],
            land: frozenset[Cell],
            blocked: frozenset[Cell],
        ) -> None:
            if time.time() > deadline:
                raise TimeoutError
            if len(found) >= 2:
                return
            if not todo:
                sea = self._all_cells - land
                if self._connected(sea) and not self._has_pool(sea):
                    found.append(land)
                return
            possible = {
                k: [s for s in options[k] if not (s & land or s & blocked)]
                for k in todo
            }
            if any(not p for p in possible.values()):
                return
            reachable = set(land).union(*(s for p in possible.values() for s in p))
            if any(not (sq & reachable) for sq in self._squares):
                return
            sure_sea = self._all_cells - reachable
            if sure_sea and not self._connected_within(sure_sea, self._all_cells - land):
                return
            k = min(todo, key=lambda x: len(possible[x]))
            for shape in possible[k]:
                border = {q for p in shape for q in self._neighbors(*p)} - shape
                place(todo - {k}, land | shape, blocked | border)

        place(frozenset(clues), frozenset(), frozenset())
        return found

    def _make_grid(self, clues: dict[Cell, set[Cell]]) -> list[list[int]]:
        grid = [[0] * self._size for _ in range(self._size)]
        for (r, c), island in clues.items():
            grid[r][c] = len(island)
        return grid

    def generate(self) -> tuple[list[list[int]], set[Cell]]:
        # cerca un puzzle con soluzione unica per `seconds` secondi,
        # poi si accontenta di un puzzle valido.
        # Restituisce (griglia con i numeri, insieme delle celle di terra della soluzione)
        deadline = time.time() + self._seconds
        while True:
            islands = self._random_solution()
            land = set().union(*islands)
            clues = {random.choice(sorted(isl)): isl for isl in islands}
            grid = self._make_grid(clues)
            if time.time() >= deadline:
                return grid, land
            for _ in range(15):
                grid = self._make_grid(clues)
                try:
                    solutions = self._count_solutions(
                        {k: len(v) for k, v in clues.items()}, deadline
                    )
                except TimeoutError:
                    return grid, land
                if len(solutions) == 1:
                    return grid, land
                # due soluzioni: si spostano i numeri nella zona ambigua
                diff = solutions[0] ^ solutions[1]
                zone = diff | {q for p in diff for q in self._neighbors(*p)}
                clues = {
                    (random.choice(sorted(isl)) if isl & zone else cell): isl
                    for cell, isl in clues.items()
                }


if __name__ == "__main__":
    gen = Generator(7, [1, 2, 3, 4, 5])
    grid, land = gen.generate()
    for row in grid:
        print(" ".join(str(v) if v else "." for v in row))
