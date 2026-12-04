from src.game_engine import NurikabeGui, NurikabeGame
from src.lib.g2d import main_loop
# TODO Sistemare main e incapsulare in classi oggetto

# def update():
#     difficulty = menu.selected
#     if difficulty is None:
#         menu.draw(WIDTH, HEIGHT)
#     else:
#         level.draw_level(difficulty, WIDTH, HEIGHT)
#         if g.key_pressed("Escape"):
#             menu.selected = None
#             level.reset()

# g.init_canvas((WIDTH, HEIGHT))
# g.main_loop(update, 30)

def main():
    game = NurikabeGame()
    gui = NurikabeGui(game)
    main_loop(gui.tick)

if __name__ == "__main__":
    main()