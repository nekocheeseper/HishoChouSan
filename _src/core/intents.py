import discord


def intents(intents: dict[str, bool]) -> discord.Intents:
    _intents = discord.Intents.none()
    _intents.guilds = intents["guilds"]
    _intents.members = intents["members"]
    _intents.moderation = intents["moderation"]
    _intents.bans = intents["bans"]
    _intents.emojis = intents["emojis"]
    _intents.emojis_and_stickers = intents["emojis_and_stickers"]
    _intents.expressions = intents["expressions"]
    _intents.integrations = intents["integrations"]
    _intents.webhooks = intents["webhooks"]
    _intents.invites = intents["invites"]
    _intents.voice_states = intents["voice_states"]
    _intents.presences = intents["presences"]
    _intents.messages = intents["messages"]
    _intents.guild_messages = intents["guild_messages"]
    _intents.dm_messages = intents["dm_messages"]
    _intents.reactions = intents["reactions"]
    _intents.guild_reactions = intents["guild_reactions"]
    _intents.dm_reactions = intents["dm_reactions"]
    _intents.typing = intents["typing"]
    _intents.guild_typing = intents["guild_typing"]
    _intents.dm_typing = intents["dm_typing"]
    _intents.message_content = intents["message_content"]
    _intents.guild_scheduled_events = intents["guild_scheduled_events"]
    _intents.auto_moderation = intents["auto_moderation"]
    _intents.auto_moderation_configuration = intents["auto_moderation_configuration"]
    _intents.auto_moderation_execution = intents["auto_moderation_execution"]
    _intents.polls = intents["polls"]
    _intents.guild_polls = intents["guild_polls"]
    _intents.dm_polls = intents["dm_polls"]

    return _intents
