import sys

from classes import Game

def main():
    if len(sys.argv) < 2:
        print("Pass the dictionary path as the only argument!")
        sys.exit(1)

    dict_path = sys.argv[1]
    game = Game(dict_path)

    print(game)


if __name__ == "__main__":
    main()