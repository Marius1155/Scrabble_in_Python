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

    def __str__(self):
        return " ".join([str(tile) for tile in self.tiles])



class Board:
    def __init__(self):
        self.size = 15
        self.grid = [['' for _ in range(self.size)] for _ in range(self.size)]



class Game:
    def __init__(self, dict_file_path):
        self.dictionary = Dictionary(dict_file_path)
        self.board = Board()
        self.tile_bag = TileBag()
        self.player1 = Player()
        self.player2 = Player()
        self.player1.add_tiles(self.tile_bag.draw_tiles(7))
        self.player2.add_tiles(self.tile_bag.draw_tiles(7))

    def __str__(self):
        return f"{self.dictionary}\n\n{self.tile_bag}\n\nPlayer 1:\n{self.player1}\n\nPlayer 2:\n{self.player2}"

