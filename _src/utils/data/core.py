
from .json1 import Json

json = None


def init(base_dir):
    global dotenv, json
    json = Json(base_dir)
