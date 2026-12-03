import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from enums import Difficulty
from menu import Menu


class TestMenu(unittest.TestCase):
    def setUp(self) -> None:
        self.menu = Menu()

    def test_initial_state(self) -> None:
        self.assertIsNone(self.menu.get_selected_difficulty)

    @patch("menu.g2d")
    def test_draw_no_click(self, mock_g2d) -> None:
        mock_g2d.mouse_pos.return_value = (0, 0)
        mock_g2d.mouse_clicked.return_value = False

        selected = self.menu.draw()
        self.assertIsNone(selected)
        self.assertIsNone(self.menu.get_selected_difficulty)

    @patch("menu.g2d")
    def test_draw_click_selects_difficulty(self, mock_g2d) -> None:
        rx, ry, rw, rh = Difficulty.MEDIUM.rect
        mock_g2d.mouse_pos.return_value = (rx + rw // 2, ry + rh // 2)
        mock_g2d.mouse_clicked.return_value = True

        selected = self.menu.draw()
        self.assertEqual(selected, Difficulty.MEDIUM)
        self.assertEqual(self.menu.get_selected_difficulty, Difficulty.MEDIUM)

    @patch("menu.g2d")
    def test_draw_click_outside_keeps_none(self, mock_g2d) -> None:
        mock_g2d.mouse_pos.return_value = (5, 5)
        mock_g2d.mouse_clicked.return_value = True

        selected = self.menu.draw()
        self.assertIsNone(selected)

    @patch("menu.g2d")
    def test_reset_clears_selection(self, mock_g2d) -> None:
        rx, ry, rw, rh = Difficulty.EASY.rect
        mock_g2d.mouse_pos.return_value = (rx + 10, ry + 10)
        mock_g2d.mouse_clicked.return_value = True
        self.menu.draw()
        self.assertEqual(self.menu.get_selected_difficulty, Difficulty.EASY)

        self.menu.reset()
        self.assertIsNone(self.menu.get_selected_difficulty)


if __name__ == "__main__":
    unittest.main()
