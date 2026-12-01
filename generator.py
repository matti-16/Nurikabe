import random
import time


def neighbors(r, c, n):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            yield rr, cc


def connected(cells, n):
    if not cells:
        return False
    first = next(iter(cells))
    seen, stack = {first}, [first]
    while stack:
        r, c = stack.pop()
        for q in neighbors(r, c, n):
            if q in cells and q not in seen:
                seen.add(q)
                stack.append(q)
    return len(seen) == len(cells)


def connected_within(targets, allowed, n):
    first = next(iter(targets))
    seen, stack = {first}, [first]
    while stack:
        r, c = stack.pop()
        for q in neighbors(r, c, n):
            if q in allowed and q not in seen:
                seen.add(q)
                stack.append(q)
    return targets <= seen


def has_pool(sea, n):
    return bool(pool_cells(sea, n))


def pool_cells(sea, n):
    cells = set()
    for r in range(n - 1):
        for c in range(n - 1):
            square = {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)}
            if square <= sea:
                cells |= square
    return cells


def try_island(start, land, all_cells, n, numbers):
    if start in land or any(q in land for q in neighbors(*start, n)):
        return None
    size = random.choice(numbers)
    shape = {start}
    while len(shape) < size:
        options = [q for p in shape for q in neighbors(*p, n)
                   if q not in shape
                   and not any(x in land for x in neighbors(*q, n))]
        if not options:
            break
        shape.add(random.choice(options))
    if len(shape) not in numbers:
        return None
    if not connected(all_cells - land - shape, n):
        return None
    return shape


def grow_island(cell, islands, land, all_cells, n, numbers):
    touching = [isl for isl in islands if any(q in isl for q in neighbors(*cell, n))]
    if len(touching) != 1:
        return
    isl = touching[0]
    if len(isl) + 1 not in numbers:
        return
    if not connected(all_cells - land - {cell}, n):
        return
    isl.add(cell)
    land.add(cell)


def random_solution(n, numbers):
    # isole sparse a caso, poi si rompono i quadrati 2x2 di mare rimasti
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    while True:
        land, islands = set(), []
        order = list(all_cells)
        random.shuffle(order)
        for start in order[: n * n // 3]:
            shape = try_island(start, land, all_cells, n, numbers)
            if shape:
                land |= shape
                islands.append(shape)
        for _ in range(300):
            pools = pool_cells(all_cells - land, n)
            if not pools:
                return islands
            cell = random.choice(sorted(pools))
            shape = try_island(cell, land, all_cells, n, numbers)
            if shape:
                land |= shape
                islands.append(shape)
            else:
                grow_island(cell, islands, land, all_cells, n, numbers)


def island_shapes(clue, size, n, forbidden):
    result, stack, seen = set(), [frozenset([clue])], set()
    while stack:
        shape = stack.pop()
        if len(shape) == size:
            result.add(shape)
            continue
        for p in shape:
            for q in neighbors(*p, n):
                if q not in shape and q not in forbidden:
                    bigger = shape | {q}
                    if bigger not in seen:
                        seen.add(bigger)
                        stack.append(bigger)
    return list(result)


def count_solutions(n, clues, deadline):
    # backtracking: si ferma appena trova 2 soluzioni
    clue_cells = set(clues)
    options = {}
    for cell, size in clues.items():
        forbidden = set()
        for other in clue_cells - {cell}:
            forbidden |= {other, *neighbors(*other, n)}
        options[cell] = island_shapes(cell, size, n, forbidden)
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    squares = [{(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)}
               for r in range(n - 1) for c in range(n - 1)]
    found = []

    def place(todo, land, blocked):
        if time.time() > deadline:
            raise TimeoutError
        if len(found) >= 2:
            return
        if not todo:
            sea = all_cells - land
            if connected(sea, n) and not has_pool(sea, n):
                found.append(land)
            return
        possible = {k: [s for s in options[k] if not (s & land or s & blocked)]
                    for k in todo}
        if any(not p for p in possible.values()):
            return
        reachable = set(land).union(*(s for p in possible.values() for s in p))
        if any(not (sq & reachable) for sq in squares):
            return
        sure_sea = all_cells - reachable
        if sure_sea and not connected_within(sure_sea, all_cells - land, n):
            return
        k = min(todo, key=lambda x: len(possible[x]))
        for shape in possible[k]:
            border = {q for p in shape for q in neighbors(*p, n)} - shape
            place(todo - {k}, land | shape, blocked | border)

    place(frozenset(clues), frozenset(), frozenset())
    return found


def generate(n, numbers, seconds=3.0):
    # cerca un puzzle con soluzione unica per `seconds` secondi,
    # poi si accontenta di un puzzle valido.
    # Restituisce (griglia con i numeri, insieme delle celle di terra della soluzione)
    deadline = time.time() + seconds
    while True:
        islands = random_solution(n, numbers)
        land = set().union(*islands)
        clues = {random.choice(sorted(isl)): isl for isl in islands}
        grid = make_grid(n, clues)
        if time.time() >= deadline:
            return grid, land
        for _ in range(15):
            grid = make_grid(n, clues)
            try:
                solutions = count_solutions(n, {k: len(v) for k, v in clues.items()},
                                            deadline)
            except TimeoutError:
                return grid, land
            if len(solutions) == 1:
                return grid, land
            # due soluzioni: si spostano i numeri nella zona ambigua
            diff = solutions[0] ^ solutions[1]
            zone = diff | {q for p in diff for q in neighbors(*p, n)}
            clues = {(random.choice(sorted(isl)) if isl & zone else cell): isl
                     for cell, isl in clues.items()}


def make_grid(n, clues):
    grid = [[0] * n for _ in range(n)]
    for (r, c), island in clues.items():
        grid[r][c] = len(island)
    return grid


if __name__ == "__main__":
    grid, land = generate(7, [1, 2, 3, 4, 5])
    for row in grid:
        print(" ".join(str(v) if v else "." for v in row))