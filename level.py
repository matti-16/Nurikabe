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
RED = (200, 50, 50)
BLUE = (70, 130, 180)

BUTTON = (190, 418, 120, 40)   # x, y, larghezza, altezza del pulsante "Invia"

UNKNOWN, SEA, DOT = 0, 1, 2    # stati delle celle senza numero

current = None   # nome del livello in corso
clues = None     # griglia con i numeri
state = None     # stato di ogni cella scelto dal giocatore
solved = False
message = ""     # esito dell'ultimo invio


def reset():
    global current, clues, state, solved, message
    current, clues, state, solved, message = None, None, None, False, ""


def start(name):
    global current, clues, state, solved, message
    current = name
    cfg = LEVELS[name]
    clues = generator.generate(cfg["size"], cfg["numbers"], cfg["seconds"])
    n = len(clues)
    state = [[UNKNOWN] * n for _ in range(n)]
    solved, message = False, ""


def contains(pos, rect):
    x, y = pos
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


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


def check():
    """Controlla la griglia. Restituisce "" se è corretta, altrimenti l'errore."""
    n = len(clues)
    sea = {(r, c) for r in range(n) for c in range(n) if state[r][c] == SEA}
    land = {(r, c) for r in range(n) for c in range(n) if (r, c) not in sea}

    if not sea:
        return "Non hai colorato nessuna cella di mare"
    if region(next(iter(sea)), sea, n) != sea:
        return "Il mare non e' tutto collegato"
    for r in range(n - 1):
        for c in range(n - 1):
            if {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)} <= sea:
                return "C'e' un quadrato 2x2 di mare"
    remaining = set(land)
    while remaining:
        island = region(next(iter(remaining)), land, n)
        remaining -= island
        numbers = [clues[r][c] for r, c in island if clues[r][c] > 0]
        if len(numbers) == 0:
            return "C'e' un'isola senza numero"
        if len(numbers) > 1:
            return "C'e' un'isola con piu' di un numero"
        if numbers[0] != len(island):
            return f"L'isola del {numbers[0]} ha {len(island)} celle"
    return ""


def draw_level(name, width, height):
    global solved, message
    if current != name or g.key_pressed("n"):
        start(name)                      # nuovo puzzle (anche premendo N)

    n = len(clues)
    cell = min(width - 40, height - 165) // n
    start_x = (width - n * cell) // 2
    start_y = 70

    mouse = g.mouse_pos()
    col, row = (mouse[0] - start_x) // cell, (mouse[1] - start_y) // cell
    on_cell = 0 <= row < n and 0 <= col < n and clues[row][col] == 0

    if not solved:
        # click sulle celle: sinistro = mare/puntino/vuoto, destro = puntino
        if on_cell and g.mouse_clicked():
            state[row][col] = (state[row][col] + 1) % 3
            message = ""
        elif on_cell and g.mouse_right_clicked():
            state[row][col] = UNKNOWN if state[row][col] == DOT else DOT
            message = ""
        # click sul pulsante "Invia"
        elif contains(mouse, BUTTON) and g.mouse_clicked():
            message = check()
            solved = message == ""

    # ---- disegno ----
    g.clear_canvas(WHITE)
    g.set_color(BLACK)
    g.draw_text(f"{name} - {n}x{n}", (width // 2, 35), 32)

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

    # pulsante "Invia" (blu quando il mouse ci passa sopra)
    bx, by, bw, bh = BUTTON
    hovered = contains(mouse, BUTTON) and not solved
    g.set_color(BLUE if hovered else GRAY)
    g.draw_rect((bx, by), (bw, bh))
    g.set_color(BLACK, 2)
    g.draw_rect((bx, by), (bw, bh))
    g.set_color(WHITE if hovered else BLACK)
    g.draw_text("Check", (bx + bw // 2, by + bh // 2), 26)

    # esito / istruzioni
    if solved:
        g.set_color(GREEN)
        g.draw_text("Correct! You have solved the puzzle", (width // 2, height - 22), 22)
    elif message:
        g.set_color(RED)
        g.draw_text(message, (width // 2, height - 22), 22)
    else:
        g.set_color(BLACK)
        g.draw_text("N: new puzzle - Esc: menu", (width // 2, height - 22), 20)