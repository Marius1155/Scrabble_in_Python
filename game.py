from classes import Dictionary, Board, TileBag, Player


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

    def add_word(self, player, placements):
        if not placements:
            return

        rows = [r for tile, (r, c) in placements]
        columns = [c for tile, (r, c) in placements]

        rows.sort()
        columns.sort()

        if len(rows) > 1 and len(columns) > 1:
            raise ValueError("Tiles must be placed on the same line!")

        elif len(rows) > 1:
            for i in range(0, len(rows) - 1):
                if rows[i + 1] - rows[i] != 1:
                    raise ValueError("Tiles must be placed contiguously!")

        elif len(columns) > 1:
            for i in range(0, len(columns) - 1):
                if columns[i + 1] - columns[i] != 1:
                    raise ValueError("Tiles must be placed contiguously!")

        if self.board.is_empty() and not any(pos == (7, 7) for tile, pos in placements):
            raise ValueError("First word must use the middle square!")

        is_connected = False
        if columns[0] - 1 >= 0:
            for row in rows:
                if not self.board.square_is_empty(row, columns[0] - 1):
                    is_connected = True

        if columns[len(columns) - 1] + 1 <= 14:
            for row in rows:
                if not self.board.square_is_empty(row, columns[len(columns) - 1] + 1):
                    is_connected = True

        if rows[0] - 1 >= 0:
            for column in columns:
                if not self.board.square_is_empty(rows[0] - 1, column):
                    is_connected = True

        if rows[len(rows) - 1] + 1 <= 14:
            for column in columns:
                if not self.board.square_is_empty(rows[len(rows) - 1] + 1, column):
                    is_connected = True

        if not is_connected:
            raise ValueError("Word must be connected to an already existing word!")

        # when making is_connected true,
        # also save where those connected letters are and what way
        # they will be used to create a word (vertically or horizontally)

        word = "".join([tile.get_letter() for tile, pos in placements])

        if not self.dictionary.__contains__(word):
            raise ValueError("Word is not in the dictionary!")

        score = 0
        multiply_by = 1
        for tile, pos in placements:
            tile_score = tile.get_score()
            premium = self.board.get_premium_at(pos)

            if premium:
                if premium[0] == 'L':
                    tile_score = tile_score * int(premium[2])
                elif premium[0] == 'W':
                    multiply_by = multiply_by * int(premium[1])

            score += tile_score

        score *= multiply_by

        player.update_score(score)
        player.remove_tiles([tile for tile, pos in placements])
        player.add_tiles(self.tile_bag.draw_tiles(len(placements)))

        # add words to board

        return score

