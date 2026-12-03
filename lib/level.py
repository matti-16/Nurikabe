from lib.fondinfo import g2d as g
from lib import generator

# lato della griglia, numeri possibili, secondi per cercare la soluzione unica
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

SUBMIT = (85, 418, 150, 40)      # x, y, larghezza, altezza
SOLUTION = (265, 418, 150, 40)

UNKNOWN, SEA, DOT = 0, 1, 2

current = None
clues = None
state = None
solution = None
solved = False
shown = False
score = 0
message = ""


def reset():
    global current, clues, state, solved, shown, message
    current, clues, state, solved, shown, message = None, None, None, False, False, ""


def start(name):
    global current, clues, state, solution, solved, shown, message
    current = name
    cfg = LEVELS[name]
    clues, solution = generator.generate(cfg["size"], cfg["numbers"], cfg["seconds"])
    n = len(clues)
    state = [[UNKNOWN] * n for _ in range(n)]
    solved, shown, message = False, False, ""


def show_solution():
    n = len(clues)
    for r in range(n):
        for c in range(n):
            state[r][c] = DOT if (r, c) in solution else SEA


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
    n = len(clues)
    sea = {(r, c) for r in range(n) for c in range(n) if state[r][c] == SEA}
    land = {(r, c) for r in range(n) for c in range(n) if (r, c) not in sea}

    if not sea:
        return "You haven't shaded any sea cells"
    if region(next(iter(sea)), sea, n) != sea:
        return "The sea is not all connected"
    for r in range(n - 1):
        for c in range(n - 1):
            if {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)} <= sea:
                return "There is a 2x2 block of sea"
    remaining = set(land)
    while remaining:
        island = region(next(iter(remaining)), land, n)
        remaining -= island
        numbers = [clues[r][c] for r, c in island if clues[r][c] > 0]
        if len(numbers) == 0:
            return "There is an island without a number"
        if len(numbers) > 1:
            return "There is an island with more than one number"
        if numbers[0] != len(island):
            return f"The island of {numbers[0]} has {len(island)} cells"
    return ""


def draw_button(text, rect, mouse, active):
    x, y, w, h = rect
    hovered = active and contains(mouse, rect)
    g.set_color(BLUE if hovered else GRAY)
    g.draw_rect((x, y), (w, h))
    g.set_color(BLACK, 2)
    g.draw_rect((x, y), (w, h))
    g.set_color(WHITE if hovered else BLACK)
    g.draw_text(text, (x + w // 2, y + h // 2), 22)


def draw_level(name, width, height):
    global solved, shown, message, score
    if current != name or g.key_pressed("n"):
        start(name)

    n = len(clues)
    cell = min(width - 40, height - 165) // n
    start_x = (width - n * cell) // 2
    start_y = 70

    mouse = g.mouse_pos()
    col, row = (mouse[0] - start_x) // cell, (mouse[1] - start_y) // cell
    on_cell = 0 <= row < n and 0 <= col < n and clues[row][col] == 0

    if not solved and not shown:
        # sinistro: vuoto -> mare -> puntino, destro: puntino
        if on_cell and g.mouse_clicked():
            state[row][col] = (state[row][col] + 1) % 3
            message = ""
        elif on_cell and g.mouse_right_clicked():
            state[row][col] = UNKNOWN if state[row][col] == DOT else DOT
            message = ""
        elif contains(mouse, SUBMIT) and g.mouse_clicked():
            message = check()
            solved = message == ""
            if solved:
                score += 2
        elif contains(mouse, SOLUTION) and g.mouse_clicked():
            show_solution()
            shown = True
            score -= 2

    g.clear_canvas(WHITE)
    g.set_color(BLACK)
    g.draw_text(f"{name} - {n}x{n}", (width // 2, 35), 32)
    g.draw_text(f"Score: {score}", (width - 60, 35), 20)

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

    active = not solved and not shown
    draw_button("Check", SUBMIT, mouse, active)
    draw_button("View solution", SOLUTION, mouse, active)

    if shown:
        g.set_color(BLUE)
        g.draw_text("Solution shown (-2) - N: new puzzle", (width // 2, height - 22), 22)
    elif solved:
        g.set_color(GREEN)
        g.draw_text("Correct! You solved the puzzle (+2)", (width // 2, height - 22), 22)
    elif message:
        g.set_color(RED)
        g.draw_text(message, (width // 2, height - 22), 22)
    else:
        g.set_color(BLACK)
        g.draw_text("N: new puzzle - Esc: menu", (width // 2, height - 22), 20)