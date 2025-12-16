import random

class Dictionary:
    def __init__(self, file_path):
        self.words = set()
        self.load_words(file_path)

    def load_words(self, file_path):
        try:
            with open(file_path) as f:
                self.words = set(word.strip().upper() for word in f)
        except FileNotFoundError:
            raise FileNotFoundError(f"File {file_path} not found")

    def __contains__(self, word):
        return word.upper() in self.words

    def __len__(self):
        return len(self.words)

    def __str__(self):
        return f"Words: {self.words}"



class Tile:
    def __init__(self, letter, score):
        self.letter = letter
        self.score = score

    def get_letter(self):
        return self.letter

    def get_score(self):
        return self.score

    def __str__(self):
        return f"[{self.letter},{self.score}]"

    def __repr__(self):
        return f"Tile({self.letter}, {self.score})"



class TileBag:
    INITIAL_BAG = {
        'A': {'count': 9, 'score': 1},
        'B': {'count': 2, 'score': 3},
        'C': {'count': 2, 'score': 3},
        'D': {'count': 4, 'score': 2},
        'E': {'count': 12, 'score': 1},
        'F': {'count': 2, 'score': 4},
        'G': {'count': 3, 'score': 2},
        'H': {'count': 2, 'score': 4},
        'I': {'count': 9, 'score': 1},
        'J': {'count': 1, 'score': 8},
        'K': {'count': 1, 'score': 5},
        'L': {'count': 4, 'score': 1},
        'M': {'count': 2, 'score': 3},
        'N': {'count': 6, 'score': 1},
        'O': {'count': 8, 'score': 1},
        'P': {'count': 2, 'score': 3},
        'Q': {'count': 1, 'score': 10},
        'R': {'count': 6, 'score': 1},
        'S': {'count': 4, 'score': 1},
        'T': {'count': 6, 'score': 1},
        'U': {'count': 4, 'score': 1},
        'V': {'count': 2, 'score': 4},
        'W': {'count': 2, 'score': 4},
        'X': {'count': 1, 'score': 8},
        'Y': {'count': 2, 'score': 4},
        'Z': {'count': 1, 'score': 10},
        ' ': {'count': 2, 'score': 0},
    }
    def __init__(self):
        self.tiles = []

        for letter, data in self.INITIAL_BAG.items():
            for _ in range(data['count']):
                self.tiles.append(Tile(letter, data['score']))
        random.shuffle(self.tiles)

    def draw_tiles(self, count):
        drawn_tiles = []
        for _ in range(count):
            if self.tiles:
                drawn_tiles.append(self.tiles.pop())
        return drawn_tiles

    def put_back_tiles(self, tiles):
        for tile in tiles:
            self.tiles.append(tile)

    def remaining_tiles(self):
        return len(self.tiles)

    def __str__(self):
        return f"Tiles: {self.tiles}"



class Player:
    def __init__(self):
        self.tiles = []
        self.score = 0

    def add_tiles(self, new_tiles):
        self.tiles += new_tiles

    def update_score(self, new_score):
        self.score += new_score

    def remove_tiles(self, tiles_to_remove):
        for tile in tiles_to_remove:
            self.tiles.remove(tile)

    def remove_tile_at_given_index(self, index):
        return self.tiles.pop(index)

    def __str__(self):
        return " ".join([str(tile) for tile in self.tiles])



class Board:
    def __init__(self):
        self.size = 15
        self.grid = [[None for _ in range(self.size)] for _ in range(self.size)]
        self.premiums = {
            # TW
            (0, 0): ('W', 3), (0, 7): ('W', 3), (0, 14): ('W', 3), (7, 0): ('W', 3),
            (7, 14): ('W', 3), (14, 0): ('W', 3), (14, 7): ('W', 3), (14, 14): ('W', 3),

            # DW
            (1, 1): ('W', 2), (2, 2): ('W', 2), (3, 3): ('W', 2), (4, 4): ('W', 2),
            (1, 13): ('W', 2), (2, 12): ('W', 2), (3, 11): ('W', 2), (4, 10): ('W', 2),
            (10, 4): ('W', 2), (11, 3): ('W', 2), (12, 2): ('W', 2), (13, 1): ('W', 2),
            (10, 10): ('W', 2), (11, 11): ('W', 2), (12, 12): ('W', 2), (13, 13): ('W', 2),
            (7, 7): ('W', 2),

            # TL
            (1, 5): ('L', 3), (1, 9): ('L', 3),(5, 1): ('L', 3), (5, 5): ('L', 3), (5, 9): ('L', 3), (5, 13): ('L', 3),
            (9, 1): ('L', 3), (9, 5): ('L', 3), (9, 9): ('L', 3), (9, 13): ('L', 3),(13, 5): ('L', 3), (13, 9): ('L', 3),

            # DL
            (0, 3): ('L', 2), (0, 11): ('L', 2),(2, 6): ('L', 2), (2, 8): ('L', 2),
            (3, 0): ('L', 2), (3, 7): ('L', 2), (3, 14): ('L', 2), (6, 2): ('L', 2),
            (6, 6): ('L', 2), (6, 8): ('L', 2), (6, 12): ('L', 2), (7, 3): ('L', 2),
            (7, 11): ('L', 2), (8, 2): ('L', 2), (8, 6): ('L', 2), (8, 8): ('L', 2),
            (8, 12): ('L', 2), (11, 0): ('L', 2), (11, 7): ('L', 2), (11, 14): ('L', 2),
            (12, 6): ('L', 2), (12, 8): ('L', 2), (14, 3): ('L', 2), (14, 11): ('L', 2),
        }

    def is_empty(self):
        return all(cell is None for row in self.grid for cell in row)

    def square_is_empty(self, i, j):
        if i < 0 or i > 14 or j < 0 or j > 14:
            return True

        return self.grid[i][j] is None

    def get_premium_at(self, position):
        return self.premiums.get(position, None)

    def get_tile(self, position):
        row, col = position
        return self.grid[row][col]

    def add_letters(self, letters):
        for tile, (row, column) in letters:
            self.grid[row][column] = tile


























