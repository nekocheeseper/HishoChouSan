import discord


def intents():
    """Create and configure the Discord bot intents."""

    intents = discord.Intents.default()
    intents.message_content = True

    # TODO
    # intents = discord.Intents.none()
    # intents.guilds = ...

    return intents
