import gc
import importlib

from _src.utils.discord import Bot

from . import event_log

modules = [event_log]
first = True


def update() -> None:
    for module in modules:
        importlib.reload(module)
        module.update()


async def setup(bot: Bot) -> None:
    global first
    if not first:
        update()
    for module in modules:
        await bot.add_cog(module.COG(bot))
    if first:
        first = False


async def teardown(bot: Bot) -> None:
    for module in modules:
        await bot.remove_cog(module.COG.qualified_name)

    gc.collect()
