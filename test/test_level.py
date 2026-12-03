import os
import random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from enums import CellState, Difficulty, LevelButton
from level import Level


class TestLevel(unittest.TestCase):
    def setUp(self) -> None:
        random.seed(7)
        self.level = Level()

    def test_initial_state(self) -> None:
        self.assertEqual(self.level.score, 0)
        self.assertFalse(self.level.solved)
        self.assertFalse(self.level.shown)
        self.assertEqual(self.level.check(), "Level not started")

    def test_start_and_show_solution(self) -> None:
        self.level.start(Difficulty.EASY)
        self.assertIsNotNone(self.level._clues)
        self.assertIsNotNone(self.level._state)
        self.assertIsNotNone(self.level._solution)
        self.assertEqual(len(self.level._clues), Difficulty.EASY.size)
        self.assertEqual(self.level.check(), "You haven't shaded any sea cells")

        self.level.show_solution()
        self.assertEqual(self.level.check(), "")

    def test_check_validation_errors(self) -> None:
        # Griglia 3x3 controllata manualmente
        self.level._clues = [
            [1, 0, 1],
            [0, 0, 0],
            [0, 0, 0],
        ]

        # Mare disconnesso
        self.level._state = [
            [CellState.DOT, CellState.SEA, CellState.DOT],
            [CellState.DOT, CellState.DOT, CellState.DOT],
            [CellState.SEA, CellState.DOT, CellState.DOT],
        ]
        self.assertEqual(self.level.check(), "The sea is not all connected")

        # Blocco 2x2 di mare
        self.level._state = [
            [CellState.DOT, CellState.SEA, CellState.SEA],
            [CellState.DOT, CellState.SEA, CellState.SEA],
            [CellState.DOT, CellState.DOT, CellState.DOT],
        ]
        self.assertEqual(self.level.check(), "There is a 2x2 block of sea")

        # Isola senza numero
        self.level._clues = [
            [1, 0, 0],
            [0, 0, 0],
            [0, 0, 0],
        ]
        self.level._state = [
            [CellState.DOT, CellState.SEA, CellState.DOT],
            [CellState.SEA, CellState.SEA, CellState.SEA],
            [CellState.SEA, CellState.DOT, CellState.SEA],
        ]
        self.assertEqual(self.level.check(), "There is an island without a number")

        # Isola con piu di un numero
        self.level._clues = [
            [1, 0, 1],
            [0, 0, 0],
            [0, 0, 0],
        ]
        self.level._state = [
            [CellState.DOT, CellState.DOT, CellState.DOT],
            [CellState.SEA, CellState.SEA, CellState.SEA],
            [CellState.SEA, CellState.DOT, CellState.SEA],
        ]
        self.assertEqual(
            self.level.check(), "There is an island with more than one number"
        )

        # Isola con dimensione errata
        self.level._clues = [
            [2, 0, 1],
            [0, 0, 0],
            [1, 0, 1],
        ]
        self.level._state = [
            [CellState.DOT, CellState.SEA, CellState.DOT],
            [CellState.SEA, CellState.SEA, CellState.SEA],
            [CellState.DOT, CellState.SEA, CellState.DOT],
        ]
        # (0,0) e' isola di 1 invece di 2
        self.assertEqual(self.level.check(), "The island of 2 has 1 cells")

    def test_reset_preserves_score(self) -> None:
        self.level.start(Difficulty.EASY)
        self.level._score = 4
        self.level._solved = True
        self.level.reset()

        self.assertEqual(self.level.score, 4)
        self.assertFalse(self.level.solved)
        self.assertFalse(self.level.shown)
        self.assertIsNone(self.level._clues)
        self.assertIsNone(self.level._state)

    @patch("level.g")
    def test_draw_interactions_and_buttons(self, mock_g) -> None:
        mock_g.key_pressed.return_value = False
        mock_g.mouse_pos.return_value = (0, 0)
        mock_g.mouse_clicked.return_value = False
        mock_g.mouse_right_clicked.return_value = False

        # Primo draw avvia il livello
        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertIsNotNone(self.level._clues)
        n = len(self.level._clues)
        cell = min(500 - 40, 500 - 165) // n
        start_x = (500 - n * cell) // 2
        start_y = 70

        # Trova una cella vuota (senza indizio)
        empty_r, empty_c = next(
            (r, c)
            for r in range(n)
            for c in range(n)
            if self.level._clues[r][c] == 0
        )
        cell_pos = (
            start_x + empty_c * cell + cell // 2,
            start_y + empty_r * cell + cell // 2,
        )

        # Click sinistro: UNKNOWN -> SEA -> DOT -> UNKNOWN
        mock_g.mouse_pos.return_value = cell_pos
        mock_g.mouse_clicked.return_value = True
        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertEqual(self.level._state[empty_r][empty_c], CellState.SEA)

        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertEqual(self.level._state[empty_r][empty_c], CellState.DOT)

        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertEqual(self.level._state[empty_r][empty_c], CellState.UNKNOWN)

        # Click destro: UNKNOWN -> DOT -> UNKNOWN
        mock_g.mouse_clicked.return_value = False
        mock_g.mouse_right_clicked.return_value = True
        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertEqual(self.level._state[empty_r][empty_c], CellState.DOT)

        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertEqual(self.level._state[empty_r][empty_c], CellState.UNKNOWN)

        # Click su View solution: shown=True, score -= 2
        mock_g.mouse_right_clicked.return_value = False
        mock_g.mouse_clicked.return_value = True
        sx, sy, sw, sh = LevelButton.SOLUTION
        mock_g.mouse_pos.return_value = (sx + sw // 2, sy + sh // 2)
        self.level.draw(Difficulty.EASY, 500, 500)
        self.assertTrue(self.level.shown)
        self.assertEqual(self.level.score, -2)

    @patch("level.g")
    def test_draw_submit_solved(self, mock_g) -> None:
        mock_g.key_pressed.return_value = False
        mock_g.mouse_pos.return_value = (0, 0)
        mock_g.mouse_clicked.return_value = False
        mock_g.mouse_right_clicked.return_value = False

        self.level.start(Difficulty.EASY)
        self.level.show_solution()

        bx, by, bw, bh = LevelButton.SUBMIT
        mock_g.mouse_pos.return_value = (bx + bw // 2, by + bh // 2)
        mock_g.mouse_clicked.return_value = True
        self.level.draw(Difficulty.EASY, 500, 500)

        self.assertTrue(self.level.solved)
        self.assertEqual(self.level.score, 2)


if __name__ == "__main__":
    unittest.main()
