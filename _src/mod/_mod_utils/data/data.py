import asyncio
import copy
import json
import os

DEFAULT_USER = {
    "name": "NULL",
    "display_name": "NULL",
    "抽卡次數:": 0,
    "五星:": 0,
    "五星(歪):": 0,
    "四星:": 0,
    "三星:": 0,
    "釣到的魚:": 0,
    "老虎機次數:": 0,
    "中獎次數:": 0
}

data = {}
data_file = "data/mod/cache.json"
_save_task = None

def _load():
    global data
    if not os.path.exists(data_file):
        return {}
    if os.path.getsize(data_file) == 0:
        return {}

    with open(
        data_file,
        "r",
        encoding="utf-8"
    ) as f:
        data = json.load(f)


def _save():
    with open(
        data_file,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


async def check(interaction):
    user_id = str(interaction.user.id)

    if user_id not in data:
        data[user_id] = copy.deepcopy(DEFAULT_USER)

    user = data[user_id]

    for key, value in DEFAULT_USER.items():
        if key not in user:
            user[key] = copy.deepcopy(value)

    user["name"] = interaction.user.name
    user["display_name"] = interaction.user.display_name

    await lazy_save()

    return user


async def delete(user_id):
    global data  # noqa: PLW0602

    user_id = str(user_id)

    if user_id not in data:
        return False

    del data[user_id]

    await lazy_save()

    return True


async def lazy_save(delay=5):
    global _save_task

    if _save_task and not _save_task.done():
        _save_task.cancel()

    async def save():
        try:
            await asyncio.sleep(delay)
            _save()
        except asyncio.CancelledError:
            pass

    _save_task = asyncio.create_task(save())