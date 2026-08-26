import asyncio
import copy
import json
import os

DEFAULT = {"chat_context": {}, "community_chat_context": {}}

data = {}
data_file = "data/mod/ai_data.json"
_save_task = None


def _load():
    global data
    if not os.path.exists(data_file):
        return {}
    if os.path.getsize(data_file) == 0:
        return {}

    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data


def _save():
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


async def check(interaction):
    user_id = str(interaction.user.id)

    if user_id not in data:
        data[user_id] = copy.deepcopy(DEFAULT)

    user = data[user_id]

    for key, value in DEFAULT.items():
        if key not in user:
            user[key] = copy.deepcopy(value)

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
