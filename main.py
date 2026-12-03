from src.lib import g2d as g
from src import menu
from src import level

WIDTH, HEIGHT = 500, 500


def update():
    difficulty = menu.selected
    if difficulty is None:
        menu.draw(WIDTH, HEIGHT)
    else:
        level.draw_level(difficulty, WIDTH, HEIGHT)
        if g.key_pressed("Escape"):
            menu.selected = None
            level.reset()


g.init_canvas((WIDTH, HEIGHT))
g.main_loop(update, 30)