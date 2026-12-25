import pathlib

from _src import main

if __name__ == "__main__":
    base_dir: pathlib.Path = pathlib.Path(__file__).resolve().parent
    main = main.Main(base_dir)
    main.run()
