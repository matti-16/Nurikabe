from src.lib import g2d as g
from src.enums import Canvas, Difficulty
from src.menu import Menu
from src.level import Level

class Game:
    def __init__(
        self, 
        scale: int = 2, w: int = Canvas.WIDTH, h: int = Canvas.HEIGHT
    ) -> None:
        self._width = w
        self._height = h
        self._dim = (w, h)
        self._scale = scale
        self._difficulty: Difficulty | None = None
        self._game_menu = Menu(w, h)
        self._level = Level(w, h)
        g.init_canvas(self._dim, self._scale)

    def run(self) -> None:
        if self._difficulty is None:
            self._game_menu.draw()
            self._difficulty = self._game_menu.get_selected_difficulty
        else:
            self._level.draw(self._difficulty, self._width, self._height)
            if g.key_pressed("Escape"):
                self._difficulty = None
                self._game_menu.reset()
                self._level.reset()
            if self._level.solved == True:
                debounce = 0
                while debounce < 60:
                    debounce += 1
                self._level.reset()

    def start(self, fps: int = 30) -> None:
        g.main_loop(self.run, fps)
