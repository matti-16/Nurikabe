from lib import g2d as g
import menu
import level

WIDTH, HEIGHT = 500, 500


def update():
    difficulty = menu.selected
    if difficulty == None:
        menu.draw(WIDTH, HEIGHT)
    elif difficulty == "Easy":
        level.draw_level("Easy", WIDTH, HEIGHT)
    elif difficulty == "Medium":
        level.draw_level("Medium", WIDTH, HEIGHT)
    elif difficulty == "Hard":
        level.draw_level("Hard", WIDTH, HEIGHT)


g.init_canvas((WIDTH, HEIGHT))
g.main_loop(update, 30)