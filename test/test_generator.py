import os
import random
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from generator import Generator


class TestGenerator(unittest.TestCase):
    def setUp(self) -> None:
        random.seed(42)

    def test_neighbors_corner_and_center(self) -> None:
        gen = Generator(5, [1, 2, 3])
        self.assertEqual(set(gen._neighbors(0, 0)), {(1, 0), (0, 1)})
        self.assertEqual(
            set(gen._neighbors(2, 2)), {(3, 2), (1, 2), (2, 3), (2, 1)}
        )

    def test_connected(self) -> None:
        gen = Generator(4, [1, 2])
        self.assertFalse(gen._connected(set()))
        self.assertTrue(gen._connected({(0, 0), (0, 1), (1, 1)}))
        self.assertFalse(gen._connected({(0, 0), (2, 2)}))

    def test_connected_within(self) -> None:
        gen = Generator(4, [1, 2])
        allowed = {(0, 0), (0, 1), (0, 2), (1, 2)}
        self.assertTrue(gen._connected_within({(0, 0), (1, 2)}, allowed))
        self.assertFalse(gen._connected_within({(0, 0), (3, 3)}, allowed))

    def test_pool_detection(self) -> None:
        gen = Generator(4, [1, 2])
        no_pool = {(0, 0), (0, 1), (1, 0)}
        self.assertFalse(gen._has_pool(no_pool))
        self.assertEqual(gen._pool_cells(no_pool), set())

        with_pool = {(1, 1), (1, 2), (2, 1), (2, 2)}
        self.assertTrue(gen._has_pool(with_pool))
        self.assertEqual(gen._pool_cells(with_pool), with_pool)

    def test_island_shapes(self) -> None:
        gen = Generator(3, [1, 2, 3])
        shapes = gen._island_shapes((0, 0), 2, forbidden=set())
        self.assertEqual(
            set(shapes),
            {frozenset({(0, 0), (0, 1)}), frozenset({(0, 0), (1, 0)})},
        )

    def test_generate_valid_puzzle(self) -> None:
        size = 5
        numbers = [1, 2, 3]
        gen = Generator(size, numbers, seconds=0.5)
        grid, land = gen.generate()

        self.assertEqual(len(grid), size)
        self.assertTrue(all(len(row) == size for row in grid))

        all_cells = {(r, c) for r in range(size) for c in range(size)}
        sea = all_cells - land
        self.assertTrue(sea)
        self.assertTrue(gen._connected(sea))
        self.assertFalse(gen._has_pool(sea))

        # Verifica che ogni isola connessa abbia esattamente un indizio pari alla sua dimensione
        remaining = set(land)
        while remaining:
            start = next(iter(remaining))
            comp = {start}
            stack = [start]
            while stack:
                r, c = stack.pop()
                for q in gen._neighbors(r, c):
                    if q in remaining and q not in comp:
                        comp.add(q)
                        stack.append(q)
            remaining -= comp
            clues_in_comp = [grid[r][c] for r, c in comp if grid[r][c] > 0]
            self.assertEqual(len(clues_in_comp), 1)
            self.assertEqual(clues_in_comp[0], len(comp))
            self.assertIn(clues_in_comp[0], numbers)

    def test_generate_zero_seconds(self) -> None:
        gen = Generator(5, [1, 2, 3], seconds=0)
        grid, land = gen.generate()
        self.assertEqual(len(grid), 5)
        self.assertTrue(len(land) > 0)


if __name__ == "__main__":
    unittest.main()
