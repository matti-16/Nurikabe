import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from enums import Canvas, Difficulty
from game_engine import Game


class TestGameEngine(unittest.TestCase):
    @patch("game_engine.Level")
    @patch("game_engine.Menu")
    @patch("game_engine.g")
    def test_init_initializes_canvas(self, mock_g, mock_menu_cls, mock_level_cls) -> None:
        engine = Game(500, 500, scale=2)
        mock_g.init_canvas.assert_called_once_with((500, 500), 2)
        mock_menu_cls.assert_called_once_with(500, 500)
        mock_level_cls.assert_called_once_with(500, 500)
        self.assertIsNone(engine._difficulty)

    @patch("game_engine.Level")
    @patch("game_engine.Menu")
    @patch("game_engine.g")
    def test_run_draws_menu_then_transitions_to_level(
        self, mock_g, mock_menu_cls, mock_level_cls
    ) -> None:
        mock_menu = MagicMock()
        mock_menu.get_selected_difficulty = Difficulty.EASY
        mock_menu_cls.return_value = mock_menu
        mock_level = MagicMock()
        mock_level_cls.return_value = mock_level
        mock_g.key_pressed.return_value = False

        engine = Game()
        # Prima chiamata: disegna il menu e seleziona la difficolta
        engine.run()
        mock_menu.draw.assert_called_once()
        self.assertEqual(engine._difficulty, Difficulty.EASY)

        # Seconda chiamata: disegna il livello
        engine.run()
        mock_level.draw.assert_called_once_with(
            Difficulty.EASY, Canvas.WIDTH, Canvas.HEIGHT
        )

    @patch("game_engine.Level")
    @patch("game_engine.Menu")
    @patch("game_engine.g")
    def test_run_escape_returns_to_menu(
        self, mock_g, mock_menu_cls, mock_level_cls
    ) -> None:
        mock_menu = MagicMock()
        mock_menu_cls.return_value = mock_menu
        mock_level = MagicMock()
        mock_level_cls.return_value = mock_level
        mock_g.key_pressed.return_value = True

        engine = Game()
        engine._difficulty = Difficulty.MEDIUM
        engine.run()

        mock_level.draw.assert_called_once_with(
            Difficulty.MEDIUM, Canvas.WIDTH, Canvas.HEIGHT
        )
        mock_g.key_pressed.assert_called_once_with("Escape")
        mock_menu.reset.assert_called_once()
        mock_level.reset.assert_called_once()
        self.assertIsNone(engine._difficulty)

    @patch("game_engine.Level")
    @patch("game_engine.Menu")
    @patch("game_engine.g")
    def test_start_calls_main_loop(
        self, mock_g, mock_menu_cls, mock_level_cls
    ) -> None:
        engine = Game()
        engine.start(fps=60)
        mock_g.main_loop.assert_called_once_with(engine.run, 60)


if __name__ == "__main__":
    unittest.main()
