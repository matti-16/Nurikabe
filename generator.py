"""Generatore di puzzle Nurikabe.

Idea: prima si costruisce a caso una SOLUZIONE valida (isole + mare),
poi si mette un solo numero dentro ogni isola. Il numero è la dimensione
dell'isola. Infine (se c'è tempo) si controlla che il puzzle abbia una
sola soluzione, così il giocatore non deve tirare a indovinare.
"""
import random
import time


def neighbors(r, c, n):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            yield rr, cc


def connected(cells, n):
    """True se tutte le celle dell'insieme sono collegate tra loro."""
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
    """True se tutte le celle `targets` si raggiungono passando per `allowed`."""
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
    """True se nel mare c'è almeno un quadrato 2x2."""
    return bool(pool_cells(sea, n))


def pool_cells(sea, n):
    """Celle che fanno parte di qualche quadrato 2x2 di mare."""
    cells = set()
    for r in range(n - 1):
        for c in range(n - 1):
            square = {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)}
            if square <= sea:
                cells |= square
    return cells


def try_island(start, land, all_cells, n, numbers):
    """Prova a far crescere un'isola da `start`. Restituisce la forma o None."""
    # una nuova isola non può toccare quelle già esistenti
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
    if not connected(all_cells - land - shape, n):   # il mare deve restare unito
        return None
    return shape


def grow_island(cell, islands, land, all_cells, n, numbers):
    """Aggiunge `cell` all'unica isola che tocca, se le regole lo permettono."""
    touching = [isl for isl in islands if any(q in isl for q in neighbors(*cell, n))]
    if len(touching) != 1:          # nessuna isola vicina, o due (si fonderebbero)
        return
    isl = touching[0]
    if len(isl) + 1 not in numbers:
        return
    if not connected(all_cells - land - {cell}, n):
        return
    isl.add(cell)
    land.add(cell)


def random_solution(n, numbers):
    """Costruisce una lista di isole (insiemi di celle) valida."""
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    while True:
        land, islands = set(), []
        # 1) isole sparse a caso
        order = list(all_cells)
        random.shuffle(order)
        for start in order[: n * n // 3]:
            shape = try_island(start, land, all_cells, n, numbers)
            if shape:
                land |= shape
                islands.append(shape)
        # 2) finché ci sono quadrati 2x2 di mare, prova a romperli:
        #    con una nuova isola oppure allargando un'isola vicina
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
        # non ci siamo riusciti: si ricomincia da capo


# ---------- controllo della soluzione unica ----------

def island_shapes(clue, size, n, forbidden):
    """Tutte le forme possibili di un'isola di `size` celle che parte da `clue`."""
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
    """Cerca le soluzioni (al massimo 2) e restituisce la lista delle terre trovate.
    Lancia TimeoutError se ci mette troppo."""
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
        # forme ancora possibili per ogni numero non ancora piazzato
        possible = {k: [s for s in options[k] if not (s & land or s & blocked)]
                    for k in todo}
        if any(not p for p in possible.values()):
            return                           # un numero non ha più spazio
        # ogni quadrato 2x2 deve poter contenere almeno una cella di terra
        reachable = set(land).union(*(s for p in possible.values() for s in p))
        if any(not (sq & reachable) for sq in squares):
            return
        # le celle che saranno sicuramente mare devono potersi ancora collegare
        sure_sea = all_cells - reachable
        if sure_sea and not connected_within(sure_sea, all_cells - land, n):
            return
        # si sceglie il numero con meno possibilità (sbaglia prima, se deve)
        k = min(todo, key=lambda x: len(possible[x]))
        for shape in possible[k]:
            border = {q for p in shape for q in neighbors(*p, n)} - shape
            place(todo - {k}, land | shape, blocked | border)

    place(frozenset(clues), frozenset(), frozenset())
    return found


# ---------- funzione principale ----------

def generate(n, numbers, seconds=3.0):
    """Restituisce una griglia n x n con 0 (vuoto) e numeri (indizi).

    Prova per `seconds` secondi a trovare un puzzle con soluzione unica;
    se non ci riesce, restituisce comunque un puzzle valido.
    """
    deadline = time.time() + seconds
    while True:
        islands = random_solution(n, numbers)
        clues = {random.choice(sorted(isl)): isl for isl in islands}
        grid = make_grid(n, clues)
        if time.time() >= deadline:
            return grid                  # tempo finito (o seconds=0): va bene così
        for _ in range(15):
            grid = make_grid(n, clues)
            try:
                solutions = count_solutions(n, {k: len(v) for k, v in clues.items()},
                                            deadline)
            except TimeoutError:
                return grid
            if len(solutions) == 1:
                return grid              # soluzione unica: perfetto
            # due soluzioni diverse: le isole nella zona "ambigua"
            # ricevono il numero in un'altra cella e si riprova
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
    for row in generate(7, [1, 2, 3, 4, 5]):
        print(" ".join(str(v) if v else "." for v in row))