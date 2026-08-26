from .dotenv1 import Dotenv
from .json1 import Json

dotenv = None
json = None


def init(base_dir):
    global dotenv, json
    dotenv = Dotenv(base_dir)
    json = Json(base_dir)
