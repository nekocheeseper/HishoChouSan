import random

from . import check, lazy_save


def random_multinomial(n, p):
        result = []
        n_buffer = n
        for pi in p[:-1]:
            mean = n_buffer * pi
            sigma = (n * pi * (1 - pi)) ** 0.5
            noise = random.gauss(0, sigma)
            res = max(0, int(mean + noise))
            if res > 0:
                result.append(res)
                n_buffer -= res
            else:
                result.append(0)
        result.append(n_buffer)
        return result

async def gacha(interaction, count):
    try:
        if count is not None:
            count = int(count)
        else:
            count = 10
    except ValueError:
        await interaction.response.send_message("?")
        return
    if len(str(count)) > 300:
        await interaction.response.send_message(f"抽了 {count} 次： 電腦爆炸了.")
        return
    if count < 1:
        await interaction.response.send_message("?")
        return
    bonus = 0
    if count >= 150:
        bonus = count // 150
    probability = [0.02, 0.025, 0.3, 0.655]
    result = random_multinomial(count, probability)
    response = f"抽了 {count} 次：\n"
    if result[0] > 0:
        response += f"五星: {result[0]}\n"
    if result[1] > 0:
        response += f"五星(歪): {result[1]}\n"
    if result[2] > 0:
        response += f"四星: {result[2]}\n"
    if result[3] > 0:
        response += f"三星: {result[3]}\n"
    if bonus > 0:
        response += f"保底: {bonus}\n"
    await interaction.response.send_message(response)
    user = await check(interaction)
    user["抽卡次數:"] += count
    user["五星:"] += result[0] + bonus
    user["五星(歪):"] += result[1]
    user["四星:"] += result[2]
    user["三星:"] += result[3]
    await lazy_save()
    return