# Scrabble in Python

A two-player Scrabble game for the desktop, built in Python with Tkinter as a university project.

<p align="center"><img src="docs/screenshot.png" alt="A game in progress" width="560"></p>

## What it does

- **Full placement rules**: tiles go in one line with no gaps, every move connects to the words
  already on the board, and the first word has to cross the centre square.
- **Dictionary check**: every word a move forms, across and down, is checked against the
  SOWPODS word list (~268k words).
- **Scoring**: letter and word multipliers on premium squares, plus the extra words formed
  across the main one.
- **Turns**: submit, recall tiles, pass or swap. A player who passes twice in a row forfeits;
  otherwise the game ends when the bag is empty and a player has used all their tiles, and
  leftover tiles are subtracted from each score.

## Run it

```bash
pip install tkmacosx        # macOS buttons
python scrabble.py sowpods.txt
```

## Code

| File | |
|---|---|
| `classes.py` | Dictionary, tiles, tile bag, players and the board with its premium squares |
| `game.py` | Move validation and scoring |
| `gui.py` | The Tkinter interface and turn flow |
| `scrabble.py` | Entry point |
