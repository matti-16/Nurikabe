from src.lib.boardgame import BoardGame
from src.lib.boardgamegui import BoardGameGui
from enums.game_enums import Game_sizes
from src.lib.g2d import *

# FIXME da implementare funzioni classe padre
class NurikabeGame(BoardGame):
    def __init__(self):
        super.__init__()
        init_canvas(Game_sizes.size.value)

# TODO Funzioni tick, write e update_buttons in BoardGameGui preimplementate (da gestire)
class NurikabeGui(BoardGameGui):
    def __init__(self, game: NurikabeGame):
        super.__init__(game)
