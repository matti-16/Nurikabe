from lib import g2d as g

WIDTH, HEIGHT = 500, 500
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GRAY = (220, 220, 220)
BLUE = (70, 130, 180)

DIFFICULTIES = (
    ("Easy", (150, 180, 200, 55)),
    ("Medium", (150, 255, 200, 55)),
    ("Hard", (150, 330, 200, 55)),
)

selected = None


def contains(pos, rect):
    x, y = pos
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def draw(width=WIDTH, height=HEIGHT):
    global selected

    g.clear_canvas(WHITE)

    g.set_color(BLACK)
    g.draw_text("NURIKABE", (width // 2, 95), 48)
    g.draw_text("Seleziona la difficolta", (width // 2, 145), 24)

    if g.mouse_clicked():
        mouse = g.mouse_pos()
        for difficulty, rect in DIFFICULTIES:
            if contains(mouse, rect):
                selected = difficulty
                print(f"Difficolta selezionata: {difficulty}")

    mouse = g.mouse_pos()
    for difficulty, rect in DIFFICULTIES:
        hovered = contains(mouse, rect)
        g.set_color(BLUE if hovered or difficulty == selected else GRAY)
        g.draw_rect((rect[0], rect[1]), (rect[2], rect[3]))

        g.set_color(WHITE if hovered or difficulty == selected else BLACK)
        g.draw_text(difficulty, (rect[0] + rect[2] // 2,
                                 rect[1] + rect[3] // 2), 28)

    if selected:
        g.set_color(BLACK)
        g.draw_text(f"Selezionato: {selected}", (width // 2, 430), 22)

    return selected