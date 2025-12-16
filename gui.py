import tkinter as tk
from tkinter import messagebox, simpledialog
from game import Game
from tkmacosx import Button

CELL_SIZE = 70
RACK_TILE_SIZE = 80
BOARD_SIZE = 15

PREMIUM_COLORS = {
    ('W', 3): "#ff3333",
    ('W', 2): "#ffcccc",
    ('L', 3): "#4d4dff",
    ('L', 2): "#ccccff",
}

DEFAULT_BOARD_COLOR = "#f0f0f0"
TILE_COLOR_COMMITTED = "#d2b48c"
TILE_COLOR_DRAFT = "#ffff66"
SELECTED_COLOR = "#00ff00"
CENTER_COLOR = "#ffd700"

FONT_SCORE = ("Arial", 25, "bold")
FONT_TURN = ("Arial", 23)
FONT_BTN_CTRL = ("Arial", 19)
FONT_BOARD_SMALL = ("Arial", 19)
FONT_TILE_LETTER = ("Arial", 29, "bold")
FONT_TILE_SCORE = ("Arial", 14, "bold")


class ScrabbleGUI:
    def __init__(self, root, dictionary_path):
        self.root = root
        self.root.title("SCRABBLE")
        self.dictionary_path = dictionary_path
        self.consecutive_passes = [0,0]
        self.last_scores = [0,0]

        try:
            self.game = Game(dictionary_path)
        except FileNotFoundError:
            messagebox.showerror("Error", f"Could not find dictionary at: {dictionary_path}")
            root.destroy()
            return

        self.players = [self.game.player1, self.game.player2]
        self.current_player_idx = 0

        self.selected_rack_index = None
        self.board_draft = {}

        self.main_frame = tk.Frame(root, padx=20, pady=20)
        self.main_frame.pack()

        self.score_frame = tk.Frame(self.main_frame)
        self.score_frame.pack(fill=tk.X, pady=(0, 15))

        self.p1_label = tk.Label(self.score_frame, text="Player 1: 0 (last move: 0)", font=FONT_SCORE)
        self.p1_label.pack(side=tk.LEFT, expand=True)

        self.turn_label = tk.Label(self.score_frame, text="Player 1's Turn", fg="blue", font=FONT_TURN)
        self.turn_label.pack(side=tk.LEFT, padx=50)

        self.p2_label = tk.Label(self.score_frame, text="Player 2: 0 (last move: 0)", font=FONT_SCORE)
        self.p2_label.pack(side=tk.RIGHT, expand=True)

        self.board_frame = tk.Frame(self.main_frame)
        self.board_frame.pack(padx=100)

        self.board_widgets = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

        self._init_board_grid()

        self.rack_frame = tk.Frame(self.main_frame, pady=20)
        self.rack_frame.pack()

        self.controls_frame = tk.Frame(self.main_frame)
        self.controls_frame.pack(pady=20)

        tk.Button(self.controls_frame, text="Submit Move", bg="#ddffdd", command=self.submit_move, font=FONT_BTN_CTRL, padx=10, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(self.controls_frame, text="Recall Tiles", bg="#ffdddd", command=self.recall_tiles, font=FONT_BTN_CTRL, padx=10, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(self.controls_frame, text="Pass Turn", command=lambda: self.pass_turn(is_pass=True), font=FONT_BTN_CTRL, padx=10, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(self.controls_frame, text="Swap Tiles", command=self.swap_tiles, font=FONT_BTN_CTRL, padx=10, pady=5).pack(side=tk.LEFT,padx=10)

        self.refresh_ui()

    def _create_tile_widget(self, parent, tile, size, bg_color, command_callback):
        frame = tk.Frame(parent, width=size, height=size, bg=bg_color, highlightbackground="black", highlightthickness=1)
        frame.pack_propagate(False)

        lbl_letter = tk.Label(frame, text=tile.letter, font=FONT_TILE_LETTER, bg=bg_color)
        lbl_letter.place(relx=0.5, rely=0.45, anchor=tk.CENTER)

        lbl_score = tk.Label(frame, text=str(tile.score), font=FONT_TILE_SCORE, bg=bg_color)
        lbl_score.place(relx=0.92, rely=0.92, anchor=tk.SE)

        def on_click(event):
            command_callback()

        frame.bind("<Button-1>", on_click)
        lbl_letter.bind("<Button-1>", on_click)
        lbl_score.bind("<Button-1>", on_click)

        return frame

    def _init_board_grid(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                self._create_empty_square(r, c)

    def _create_empty_square(self, r, c):
        premium = self.game.board.get_premium_at((r, c))
        bg = PREMIUM_COLORS.get(premium, DEFAULT_BOARD_COLOR)

        text = ""
        if premium:
            p_type, p_mult = premium
            if p_type == 'W':
                text = "TW" if p_mult == 3 else "DW"
            elif p_type == 'L':
                text = "TL" if p_mult == 3 else "DL"

        if r == 7 and c == 7:
            bg = CENTER_COLOR
            text = "★"

        btn = Button(self.board_frame, text=text,
                     width=CELL_SIZE, height=CELL_SIZE,
                     bg=bg, fg='black', borderless=1,
                     font=FONT_BOARD_SMALL,
                     command=lambda row=r, col=c: self.on_board_click(row, col))

        btn.grid(row=r, column=c)
        self.board_widgets[r][c] = btn

    def refresh_ui(self):
        self._update_board()
        self._update_rack()
        self._update_scores()

    def _update_board(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):

                tile_draft = self.board_draft.get((r, c))

                tile_committed = None
                if not self.game.board.square_is_empty(r, c):
                    tile_committed = self.game.board.get_tile((r, c))

                current_widget = self.board_widgets[r][c]

                if tile_draft or tile_committed:
                    if current_widget is not None:
                        current_widget.destroy()
                        current_widget = None

                    target_tile = tile_draft if tile_draft else tile_committed
                    target_bg = TILE_COLOR_DRAFT if tile_draft else TILE_COLOR_COMMITTED
                    cmd = (lambda row=r, col=c: self.on_board_click(row, col)) if tile_draft else (lambda: None)

                    widget = self._create_tile_widget(self.board_frame, target_tile, CELL_SIZE, target_bg, cmd)
                    widget.grid(row=r, column=c)
                    self.board_widgets[r][c] = widget

                else:
                    if isinstance(current_widget, tk.Frame):
                        current_widget.destroy()
                        current_widget = None

                    if current_widget is None:
                        self._create_empty_square(r, c)

    def _update_rack(self):
        for widget in self.rack_frame.winfo_children():
            widget.destroy()

        current_player = self.players[self.current_player_idx]
        drafted_tiles = list(self.board_draft.values())

        for i, tile in enumerate(current_player.tiles):
            if tile in drafted_tiles:
                drafted_tiles.remove(tile)
                continue

            bg = SELECTED_COLOR if i == self.selected_rack_index else "#ffffff"

            widget = self._create_tile_widget(
                parent=self.rack_frame,
                tile=tile,
                size=RACK_TILE_SIZE,
                bg_color=bg,
                command_callback=lambda idx=i: self.on_rack_click(idx)
            )
            widget.pack(side=tk.LEFT, padx=4)


    def _update_scores(self):
        self.p1_label.config(text=f"Player 1: {self.players[0].score} (last move: {self.last_scores[0]})")
        self.p2_label.config(text=f"Player 2: {self.players[1].score} (last move: {self.last_scores[1]})")
        self.turn_label.config(text=f"Player {self.current_player_idx + 1}'s Turn")

    def on_rack_click(self, index):
        if self.selected_rack_index == index:
            self.selected_rack_index = None
        else:
            self.selected_rack_index = index
        self.refresh_ui()

    def on_board_click(self, row, col):
        if self.selected_rack_index is not None:
            if self.game.board.square_is_empty(row, col) and (row, col) not in self.board_draft:
                player = self.players[self.current_player_idx]
                tile = player.tiles[self.selected_rack_index]

                if tile.letter == ' ':
                    choice = simpledialog.askstring("Joker Tile", "Enter the letter for this blank tile:")

                    if choice and choice.isalpha() and len(choice) == 1:
                        tile.letter = choice.upper()
                    else:
                        if choice is not None:
                            messagebox.showwarning("Invalid", "Please enter a single letter (A-Z).")
                        return

                self.board_draft[(row, col)] = tile
                self.selected_rack_index = None
                self.refresh_ui()

        elif (row, col) in self.board_draft:
            tile = self.board_draft[(row, col)]

            if tile.score == 0:
                tile.letter = ' '

            del self.board_draft[(row, col)]
            self.refresh_ui()

    def recall_tiles(self):
        for tile in self.board_draft.values():
            if tile.score == 0:
                tile.letter = ' '

        self.board_draft.clear()
        self.selected_rack_index = None
        self.refresh_ui()

    def submit_move(self):
        if not self.board_draft:
            return

        current_player = self.players[self.current_player_idx]
        placements = [(tile, pos) for pos, tile in self.board_draft.items()]

        try:
            points = self.game.add_word(current_player, placements)
            messagebox.showinfo("Success", f"Word accepted! Points: {points}")
            self.board_draft.clear()

            if self.game.tile_bag.remaining_tiles() == 0 and len(current_player.tiles) == 0:
                self.end_game()
                return

            self.last_scores[self.current_player_idx] = points
            self.pass_turn()

        except ValueError as e:
            messagebox.showerror("Invalid Move", str(e))

    def pass_turn(self, is_pass=False):
        if is_pass:
            self.consecutive_passes[self.current_player_idx] += 1
            self.last_scores[self.current_player_idx] = 0
        else:
            self.consecutive_passes[self.current_player_idx] = 0

        if self.consecutive_passes[self.current_player_idx] > 1:
            winner_text = "Player 2 Wins !" if self.current_player_idx == 0 else "Player 1 Wins !"
            msg = (f"GAME OVER\n\n{winner_text}\n\nWanna play again?")

            if messagebox.askyesno("Game Over", msg):
                self.restart_game()
            else:
                self.root.destroy()

            return

        self.recall_tiles()
        self.current_player_idx = 1 - self.current_player_idx
        self.refresh_ui()

    def swap_tiles(self):
        current_player = self.players[self.current_player_idx]

        if len(self.game.tile_bag.tiles) < 7:
            messagebox.showwarning("Swap Failed", "Not enough tiles in bag to swap (need 7).")
            return

        letters_input = simpledialog.askstring("Swap Tiles", "Enter letters to swap ('ABC'):")

        if not letters_input:
            return

        letters_to_swap = letters_input.upper()
        temp_tiles = [t.letter for t in current_player.tiles]
        indices_to_swap = []

        try:
            for letter in letters_to_swap:
                if letter in temp_tiles:
                    idx = temp_tiles.index(letter)
                    indices_to_swap.append(idx)
                    temp_tiles[idx] = None
                else:
                    raise ValueError(f"You don't have the letter '{letter}'")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        tiles_to_return = []

        for index in sorted(indices_to_swap, reverse=True):
            tiles_to_return.append(current_player.remove_tile_at_given_index(index))

        new_tiles = self.game.tile_bag.draw_tiles(len(tiles_to_return))
        current_player.add_tiles(new_tiles)

        self.game.tile_bag.put_back_tiles(tiles_to_return)

        self.last_scores[self.current_player_idx] = 0
        messagebox.showinfo("Swapped", f"Swapped {len(tiles_to_return)} tiles. Turn Over.")

        self.pass_turn()

    def restart_game(self):
        self.game = Game(self.dictionary_path)
        self.players = [self.game.player1, self.game.player2]

        self.current_player_idx = 0
        self.consecutive_passes = [0,0]
        self.selected_rack_index = None
        self.board_draft = {}

        self.refresh_ui()

    def end_game(self):
        penalties = []
        for i, player in enumerate(self.players):
            penalty = sum(tile.score for tile in player.tiles)
            player.score -= penalty
            penalties.append(penalty)

        self._update_scores()

        p1_score = self.players[0].score
        p2_score = self.players[1].score

        winner_text = "It's a Tie!"
        if p1_score > p2_score:
            winner_text = "Player 1 Wins!"
        elif p2_score > p1_score:
            winner_text = "Player 2 Wins!"

        msg = (f"GAME OVER\n\nFinal Scores (after penalties):\nPlayer 1: {p1_score} (Penalty: -{penalties[0]})\nPlayer 2: {p2_score} (Penalty: -{penalties[1]})\n\n{winner_text}\n\nWanna play again?")

        if messagebox.askyesno("Game Over", msg):
            self.restart_game()
        else:
            self.root.destroy()