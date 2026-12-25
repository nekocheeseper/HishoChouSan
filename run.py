import pathlib
import sys

from _src.app import main

if __name__ == "__main__":
    sys.exit(main.run(pathlib.Path(__file__).resolve().parent))
