import json
import random

import discord

from . import check, lazy_save

keys = []
values = []

with open("data/mod/fish.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    for item in data["fish"]:
        for k, v in item.items():
            keys.append(k)
            values.append(v)


async def fishing(interaction):

    if random.randint(1, 200) == 1:
        await interaction.response.send_message(file=discord.File("data/mod/fish.mp4"))
        return

    randfish = random.choice(list(keys))
    randvalue = values[keys.index(randfish)]

    await interaction.response.send_message(
        f"{interaction.user.display_name}釣到了"
        f"{random.randint(1, 500)}cm的{randfish}，{randvalue}。"
    )

    user = await check(interaction)
    user["釣到的魚:"] += 1
    await lazy_save()