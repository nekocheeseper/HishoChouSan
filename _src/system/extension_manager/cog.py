import importlib
import pathlib

import discord
from discord import app_commands
from discord.ext import commands

from _src.utils.discord import Bot

from . import extension_manager


class Extension_Manager(commands.Cog):
    def __init__(self, bot: Bot):
        self.bot: Bot = bot
        self.loaded: list[str] = []
        self.unloaded: list[str] = []

    @app_commands.command(name="extension")
    @app_commands.choices(
        action=[
            app_commands.Choice(name="list", value="list"),
            app_commands.Choice(name="load", value="load"),
            app_commands.Choice(name="unload", value="unload"),
            app_commands.Choice(name="reload", value="reload"),
        ]
    )
    async def extension(
        self,
        interaction: discord.Interaction[Bot],
        action: app_commands.Choice[str],
        extension_name: str | None = None,
    ) -> None:
        self.update_extension()
        if action.value == "list":  # type: ignore
            await extension_manager.extension_list(interaction, self.loaded)
            return
        if not self.bot.developer_permissions(interaction.user.id):  # type: ignore
            await interaction.response.send_message("你沒有權限使用這個指令。", ephemeral=True)
            return
        if extension_name is None:
            await interaction.edit_original_response(content=(f"你沒有輸入 Extension 的名稱。"))
            return
        match action.value:  # type: ignore
            case "load":
                await extension_manager.load_extension(interaction, self.bot, extension_name)
            case "unload":
                await extension_manager.unload_extension(interaction, self.bot, extension_name)
            case "reload":
                await extension_manager.reload_extension(interaction, self.bot, extension_name)

    def update_extension(self) -> None:
        self.loaded = list(self.bot.extensions.keys())
        extensions: list[str] = []
        cog_root: list[pathlib.Path] = []
        for root in self.bot.struct["config"].start.cog_root:
            cog_root.append(self.bot.struct["base_dir"] / pathlib.Path(root))
        for root in cog_root:
            if not root.is_dir():
                continue
            for cog in root.rglob("cog.py"):
                if not cog.is_file():
                    continue
                relative_path = cog.relative_to(self.bot.struct["base_dir"] / "_src")
                module = ".".join(relative_path.with_suffix("").parts)
                extensions.append(f"_src.{module}")
        self.unloaded = []
        for e in extensions:
            if e not in self.loaded:
                self.unloaded.append(e)

    @extension.autocomplete("extension_name")
    async def choice_extension_name(
        self,
        interaction: discord.Interaction[Bot],
        current: str,
    ) -> list[app_commands.Choice[str]]:
        self.update_extension()
        action = interaction.namespace.action
        if action == "load":
            extensions = self.unloaded
        elif action in ("unload", "reload"):
            extensions = self.loaded
        else:
            extensions = []
        return [app_commands.Choice(name=name, value=name) for name in extensions if current.lower() in name.lower()][:25]


async def setup(bot: Bot):
    importlib.reload(extension_manager)
    await bot.add_cog(Extension_Manager(bot))


async def teardown(bot: Bot) -> None:
    await bot.remove_cog("Extension_Manager")
