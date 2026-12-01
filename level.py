from lib import g2d as g


LEVELS = {
    "Easy":   {"size": 5,  "cell": 70, "numbers": [1, 2, 3]},
    "Medium": {"size": 7,  "cell": 50, "numbers": [1, 2, 3, 4, 5]},
    "Hard":   {"size": 10, "cell": 40, "numbers": [1, 2, 3, 4, 5, 6, 7, 8]},
}

GRAY = (220, 220, 220)
BLACK = (30, 30, 30)


def draw_level(name, width, height):
    level = LEVELS[name]
    n, cell_size = level["size"], level["cell"]
    grid_width = n * cell_size
    grid_height = n * cell_size
    start_x = (width - grid_width) // 2
    start_y = (height - grid_height) // 2

    for row in range(n):
        for column in range(n):
            x = start_x + column * cell_size
            y = start_y + row * cell_size

            g.set_color(GRAY)
            g.draw_rect((x, y), (cell_size, cell_size))
            g.set_color(BLACK, 2)
            g.draw_rect((x, y), (cell_size, cell_size))