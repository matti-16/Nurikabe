

LEVELS = {
    "Easy":   {"size": 5,  "numbers": [1, 2, 3],          "seconds": 2},
    "Medium": {"size": 7,  "numbers": [1, 2, 3, 4, 5],    "seconds": 3},
    "Hard":   {"size": 10, "numbers": [1, 2, 3, 4, 5, 6], "seconds": 0},
}

class NurikabeLevel():
    def __init__(self):
        _current = None 
        _clues = None
        _state = None
        _solution = None
        _solved = None
        _shown = 0
        _msg = ""

    def reset(self):
        self = NurikabeLevel()

    
