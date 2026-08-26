# This is a work in progress.
# check from _src/mod/_mod_utils/ollama/core.py for the latest updates.

from discord.ext import commands, tasks

from _src.mod._mod_utils import ollama

from .chat import chat
from .data import _load, data, lazy_save

help_prompt = "輸入 \\ 來開始對話。"

class ai_chat(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
        self.ai = ollama.Ai(context=_load())

        print(self.ai.context)
        self.lock = False

    @tasks.loop(seconds=10)
    async def myloop(self):
        ...

    @myloop.before_loop
    async def before_myloop(self):
        await self.bot.wait_until_ready()

    @commands.command(name="help")
    async def help(self, ctx):
        await ctx.send(help_prompt)

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        if not isinstance(error, commands.CommandNotFound):
            return
        if self.lock:
            await ctx.send("回覆不過來啦喵!")
            return
        self.lock = True
        try:
            response = await chat(ctx, self.ai)
            await ctx.send(response)
        finally:
            self.lock = False
            data["chat_context"] = {
                str(session): context.to_dict()
                for session, context in self.ai.context.items()
            }
            await lazy_save()


async def setup(bot):
    await bot.add_cog(ai_chat(bot))
