from lib import g2d as g
import generator

# per ogni livello: lato della griglia, numeri (dimensioni delle isole) che
# possono uscire, secondi dedicati a cercare un puzzle con soluzione unica
LEVELS = {
    "Easy":   {"size": 5,  "numbers": [1, 2, 3],          "seconds": 2},
    "Medium": {"size": 7,  "numbers": [1, 2, 3, 4, 5],    "seconds": 3},
    "Hard":   {"size": 10, "numbers": [1, 2, 3, 4, 5, 6], "seconds": 0},
}

WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GRAY = (220, 220, 220)
GREEN = (40, 150, 70)

UNKNOWN, SEA, DOT = 0, 1, 2   # stati delle celle senza numero

current = None   # nome del livello in corso
clues = None     # griglia con i numeri (dal file puzzles.py)
state = None     # stato di ogni cella scelto dal giocatore
solved = False


def reset():
    global current, clues, state, solved
    current, clues, state, solved = None, None, None, False


def start(name):
    global current, clues, state, solved
    current = name
    cfg = LEVELS[name]
    clues = generator.generate(cfg["size"], cfg["numbers"], cfg["seconds"])
    n = len(clues)
    state = [[UNKNOWN] * n for _ in range(n)]
    solved = False


def neighbors(r, c, n):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            yield rr, cc


def region(start_cell, cells, n):
    """Tutte le celle di `cells` collegate a start_cell."""
    seen = {start_cell}
    stack = [start_cell]
    while stack:
        r, c = stack.pop()
        for q in neighbors(r, c, n):
            if q in cells and q not in seen:
                seen.add(q)
                stack.append(q)
    return seen


def is_solved():
    n = len(clues)
    sea = {(r, c) for r in range(n) for c in range(n) if state[r][c] == SEA}
    land = {(r, c) for r in range(n) for c in range(n) if (r, c) not in sea}

    # 1) il mare deve essere tutto collegato
    if not sea or region(next(iter(sea)), sea, n) != sea:
        return False

    # 2) niente quadrati 2x2 di mare
    for r in range(n - 1):
        for c in range(n - 1):
            if {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)} <= sea:
                return False

    # 3) ogni isola ha esattamente un numero, uguale alla sua dimensione
    remaining = set(land)
    while remaining:
        island = region(next(iter(remaining)), land, n)
        remaining -= island
        numbers = [clues[r][c] for r, c in island if clues[r][c] > 0]
        if len(numbers) != 1 or numbers[0] != len(island):
            return False
    return True


def draw_level(name, width, height):
    global solved
    if current != name or g.key_pressed("n"):
        start(name)                      # nuovo puzzle (anche premendo N)

    n = len(clues)
    cell = min(width - 40, height - 120) // n
    start_x = (width - n * cell) // 2
    start_y = 90

    # click: sinistro = mare/puntino/vuoto a rotazione, destro = puntino
    mx, my = g.mouse_pos()
    col, row = (mx - start_x) // cell, (my - start_y) // cell
    if not solved and 0 <= row < n and 0 <= col < n and clues[row][col] == 0:
        if g.mouse_clicked():
            state[row][col] = (state[row][col] + 1) % 3
            solved = is_solved()
        elif g.mouse_right_clicked():
            state[row][col] = UNKNOWN if state[row][col] == DOT else DOT
            solved = is_solved()

    # disegno
    g.clear_canvas(WHITE)
    g.set_color(BLACK)
    g.draw_text(f"{name} - {n}x{n}", (width // 2, 40), 32)

    for r in range(n):
        for c in range(n):
            x, y = start_x + c * cell, start_y + r * cell
            g.set_color(BLACK if state[r][c] == SEA else GRAY)
            g.draw_rect((x, y), (cell, cell))
            g.set_color(BLACK, 2)
            g.draw_rect((x, y), (cell, cell))
            if clues[r][c] > 0:
                g.draw_text(str(clues[r][c]), (x + cell // 2, y + cell // 2), cell * 2 // 3)
            elif state[r][c] == DOT:
                g.draw_circle((x + cell // 2, y + cell // 2), cell // 10)

    g.set_color(GREEN if solved else BLACK)
    msg = "Risolto! N: nuovo puzzle - Esc: menu" if solved else "N: nuovo puzzle - Esc: menu"
    g.draw_text(msg, (width // 2, height - 20), 20)