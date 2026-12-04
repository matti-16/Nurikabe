import sys
sys.path.append("src/lib")
from src.lib import g2d
from src.game_engine import NurikabeGui, NurikabeGame
from enums.game_enums import Game_sizes

def main():
    g2d.init_canvas(Game_sizes.size.value)
    game = NurikabeGame()
    gui = NurikabeGui(game)
    g2d.main_loop(gui.tick)

if __name__ == "__main__":
    main()