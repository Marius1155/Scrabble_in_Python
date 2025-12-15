import sys
from gui import ScrabbleGUI
import tkinter as tk


def main():
    if len(sys.argv) < 2:
        print("Pass the dictionary path as the only argument!")
        sys.exit(1)

    dict_path = sys.argv[1]
    root = tk.Tk()
    app = ScrabbleGUI(root, dict_path)

    root.mainloop()

if __name__ == "__main__":
    main()