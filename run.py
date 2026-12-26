import pathlib
import sys

from _src.app import launcher

SCRIPT: pathlib.Path = pathlib.Path(__file__).resolve()

if __name__ == "__main__":
    if launcher.BOT_FLAG in sys.argv:
        from _src.app import main

        sys.exit(main.run(SCRIPT.parent))
    sys.exit(launcher.launch(SCRIPT))
