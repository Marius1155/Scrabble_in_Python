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
        letters_for_vertical_word = {}
        letters_for_horizontal_word = {}

        if columns[0] - 1 >= 0:
            for row in rows:
                if not self.board.square_is_empty(row, columns[0] - 1):
                    letters_for_horizontal_word[row] = columns[0] - 1
                    is_connected = True

        if columns[len(columns) - 1] + 1 <= 14:
            for row in rows:
                if not self.board.square_is_empty(row, columns[len(columns) - 1] + 1):
                    letters_for_horizontal_word[row] = columns[len(columns) - 1] + 1
                    is_connected = True

        if rows[0] - 1 >= 0:
            for column in columns:
                if not self.board.square_is_empty(rows[0] - 1, column):
                    letters_for_vertical_word[column] = rows[0] - 1
                    is_connected = True

        if rows[len(rows) - 1] + 1 <= 14:
            for column in columns:
                if not self.board.square_is_empty(rows[len(rows) - 1] + 1, column):
                    letters_for_vertical_word[column] = rows[len(rows) - 1] + 1
                    is_connected = True

        if not is_connected and not self.board.is_empty():
            raise ValueError("Word must be connected to an already existing word!")


        total_score = 0
        score = 0
        multiply_by = 1
        letters = []

        # calculating score given by letters added by the current player for the main word formed
        for tile, pos in placements:
            tile_score = tile.get_score()
            letters.append((tile, pos[0], pos[1]))
            premium = self.board.get_premium_at(pos)

            if premium:
                if premium[0] == 'L':
                    tile_score = tile_score * int(premium[2])
                elif premium[0] == 'W':
                    multiply_by = multiply_by * int(premium[1])

            score += tile_score

        # calculating score given by other letters (not added by the current player) that are part of the main word formed - for when word is vertical
        if len(rows) > 1:
            i = rows[0] - 1
            while i >= 0 and not self.board.square_is_empty(i, columns[0]):
                letters.append((self.board.get_tile((i, columns[0])), i, columns[0]))
                tile_score = self.board.get_tile((i, columns[0])).get_score()

                score += tile_score
                i -= 1

            i = rows[len(rows) - 1] + 1

            while i <= 14 and not self.board.square_is_empty(i, columns[0]):
                letters.append((self.board.get_tile((i, columns[0])), i, columns[0]))
                tile_score = self.board.get_tile((i, columns[0])).get_score()

                score += tile_score
                i += 1

            score = score * multiply_by

            letters.sort(key=lambda x: x[1])  # sort by rows to get letters in order

            word = "".join([tile.get_letter() for tile, row, column in letters])

            if not self.dictionary.__contains__(word):
                raise ValueError("Word is not in the dictionary!")

            total_score += score

            self.board.add_word(letters)


        # calculating score given by other letters (not added by the current player) that are part of the main word formed - for when word is horizontal
        elif len(columns) > 1:
            i = columns[0] - 1
            while i >= 0 and not self.board.square_is_empty(rows[0], i):
                letters.append((self.board.get_tile((rows[0], i)), rows[0], i))
                tile_score = self.board.get_tile((rows[0], i)).get_score()

                score += tile_score
                i -= 1

            i = columns[len(columns) - 1] + 1

            while i <= 14 and not self.board.square_is_empty(rows[0], i):
                letters.append((self.board.get_tile((rows[0], i)), rows[0], i))
                tile_score = self.board.get_tile((rows[0], i)).get_score()

                score += tile_score
                i += 1

            score = score * multiply_by

            letters.sort(key=lambda x: x[2])  # sort by columns to get letters in order

            word = "".join([tile.get_letter() for tile, row, column in letters])

            if not self.dictionary.__contains__(word):
                raise ValueError("Word is not in the dictionary!")

            total_score += score

            self.board.add_word(letters)


        # calculating scores given by other words formed - when main word is vertical
        if len(rows) > 1:
            for tile, pos in placements:
                if self.board.square_is_empty(pos[0], pos[1] - 1) and self.board.square_is_empty(pos[0], pos[1] + 1):
                    continue

                score = 0
                multiply_by = 1
                letters = []

                tile_score = tile.get_score()
                letters.append((tile, pos[0], pos[1]))
                premium = self.board.get_premium_at(pos)

                if premium:
                    if premium[0] == 'L':
                        tile_score = tile_score * int(premium[2])
                    elif premium[0] == 'W':
                        multiply_by = multiply_by * int(premium[1])

                score += tile_score

                i = pos[1] - 1
                while i >= 0 and not self.board.square_is_empty(pos[0], i):
                    letters.append((self.board.get_tile((pos[0], i)), pos[0], i))
                    tile_score = self.board.get_tile((pos[0], i)).get_score()

                    score += tile_score
                    i -= 1

                i = pos[1] + 1

                while i <= 14 and not self.board.square_is_empty(pos[0], i):
                    letters.append((self.board.get_tile((pos[0], i)), pos[0], i))
                    tile_score = self.board.get_tile((pos[0], i)).get_score()

                    score += tile_score
                    i += 1

                score = score * multiply_by

                letters.sort(key=lambda x: x[2])  # sort by columns to get letters in order

                word = "".join([tile.get_letter() for tile, row, column in letters])

                if not self.dictionary.__contains__(word):
                    raise ValueError("Word is not in the dictionary!")

                total_score += score


        # calculating scores given by other words formed - when main word is vertical
        elif len(columns) > 1:
            for tile, pos in placements:
                if self.board.square_is_empty(pos[0] - 1, pos[1]) and self.board.square_is_empty(pos[0] + 1, pos[1]):
                    continue

                score = 0
                multiply_by = 1
                letters = []

                tile_score = tile.get_score()
                letters.append((tile, pos[0], pos[1]))
                premium = self.board.get_premium_at(pos)

                if premium:
                    if premium[0] == 'L':
                        tile_score = tile_score * int(premium[2])
                    elif premium[0] == 'W':
                        multiply_by = multiply_by * int(premium[1])

                score += tile_score

                i = pos[0] - 1
                while i >= 0 and not self.board.square_is_empty(i, pos[1]):
                    letters.append((self.board.get_tile((i, pos[1])), i, pos[1]))
                    tile_score = self.board.get_tile((i, pos[1])).get_score()

                    score += tile_score
                    i -= 1

                i = pos[0] + 1

                while i <= 14 and not self.board.square_is_empty(i, pos[1]):
                    letters.append((self.board.get_tile((i, pos[1])), i, pos[1]))
                    tile_score = self.board.get_tile((i, pos[1])).get_score()

                    score += tile_score
                    i += 1

                score = score * multiply_by

                letters.sort(key=lambda x: x[1])  # sort by rows to get letters in order

                word = "".join([tile.get_letter() for tile, row, column in letters])

                if not self.dictionary.__contains__(word):
                    raise ValueError("Word is not in the dictionary!")

                total_score += score


        player.update_score(total_score)
        player.remove_tiles([tile for tile, pos in placements])
        player.add_tiles(self.tile_bag.draw_tiles(len(placements)))

        return total_score

