import asyncio
import random

from . import check, lazy_save


async def slot_machine(interaction):
    symbols = ["🍒", "🍋", "🔔", "⭐", "💎"]
    result = []
    result.append(random.choice(symbols))
    for _ in range(2):
        if random.randint(1, 100) < 50:
            result.append(result[0])
        else:
            result.append(random.choice(symbols))
    await interaction.response.send_message(result[0])
    msg = await interaction.original_response()
    await asyncio.sleep(0.2)
    await msg.edit(content=f"{result[0]} {result[1]}")
    await asyncio.sleep(0.2)
    await msg.edit(content=f"{result[0]} {result[1]} {result[2]}")

    user = await check(interaction)
    user["老虎機次數:"] += 1

    if result[0] == result[1] == result[2]:
        user["中獎次數:"] += 1
    await lazy_save()
