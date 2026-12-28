import os
import discord
from discord import app_commands
from discord.ext import commands, tasks
from dotenv import load_dotenv
from zoneinfo import ZoneInfo

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))
# SKIP_ROLES should not be listed when the server's roles are displayed
SKIP_ROLES = ["@everyone", "Server Booster", "potato-bot"]
UPCOMING_STATUSES = (discord.EventStatus.scheduled, discord.EventStatus.active)
# Discord's maximum: threads archive after 7 days of inactivity
THREAD_AUTO_ARCHIVE_MINUTES = 7 * 24 * 60

intents = discord.Intents.default()
intents.guilds = True
intents.guild_scheduled_events = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Join Command
@bot.tree.command(name="join", 
                  description="Join an opt-in channel",
                  guild=discord.Object(id=GUILD_ID)
                  )
@app_commands.describe(channel="Choose a channel to join")
async def join(interaction: discord.Interaction, channel: str):
    role_id = None
    for role in interaction.guild.roles:
        if role.name == channel:
            role_id = role.id
    if not role_id:
        await interaction.response.send_message("Unknown channel", ephemeral=True)
        return
    role = interaction.guild.get_role(role_id)
    if role:
        await interaction.user.add_roles(role)
        await interaction.response.send_message(f"Added you to **{channel}**", ephemeral=True)
    else:
        await interaction.response.send_message(f"Role not found", ephemeral=True)


# Leave Command
@bot.tree.command(name="leave", 
                  description="leave an opt-in channel",
                  guild=discord.Object(id=GUILD_ID)
                  )
@app_commands.describe(channel="Choose a channel to leave")
async def leave(interaction: discord.Interaction, channel: str):
    role_id = None
    for role in interaction.guild.roles:
        if role.name == channel:
            role_id = role.id
    if not role_id:
        await interaction.response.send_message("Unknown channel", ephemeral=True)
        return
    role = interaction.guild.get_role(role_id)
    if role:
        await interaction.user.remove_roles(role)
        await interaction.response.send_message(f"Removed you from **{channel}**", ephemeral=True)
    else:
        await interaction.response.send_message(f"Role not found", ephemeral=True)


# Autocomplete hook for joining
@join.autocomplete("channel")
async def autocomplete_channel(interaction, current):
    all_roles = interaction.guild.roles
    return [
        app_commands.Choice(name=item.name, value=item.name)
        for item in all_roles
        if item.name not in SKIP_ROLES
    ]


# Autocomplete hook for leaving
@leave.autocomplete("channel")
async def autocomplete_channel(interaction, current):
    member_roles = interaction.user.roles
    print(member_roles)
    return [
        app_commands.Choice(name=item.name, value=item.name)
        for item in member_roles
        if item.name not in SKIP_ROLES
    ]


# Find the thread attached to the bot's post about an event, or None.
# The post is identified by the event link it contains, so nothing needs to be stored.
async def find_event_thread(event: discord.ScheduledEvent) -> discord.Thread | None:
    channel = event.guild.system_channel
    if channel is None:
        return None
    # The post is made right after the event is created, so only look at the first messages since then
    async for message in channel.history(after=discord.Object(id=event.id), oldest_first=True, limit=100):
        if message.author.id == bot.user.id and event.url in message.content:
            try:
                # A thread started from a message has the same ID as the message.
                # Fetch it, since archived threads aren't cached.
                return await event.guild.fetch_channel(message.id)
            except discord.NotFound:
                return None
    return None


# Post event notifications to system channel, with a thread for attendees
@bot.event
async def on_scheduled_event_create(event: discord.ScheduledEvent):
    g = event.guild
    if g.system_channel is None:
        print(f"No system channel set in {g.name}, so can't post about event {event.name}")
        return
    try:
        pacific_time = event.start_time.astimezone(ZoneInfo("America/Los_Angeles"))
        message = await g.system_channel.send(
            f"🗓️ {event.creator} created an event: **{event.name}** on {pacific_time.strftime('%B %d at %I:%M %p %Z')}" +
            (f"\nℹ️ {event.description}\n" if event.description else "") +
            f"\n🔗 [View event]({event.url})"
            "\n💬 Event discussion thread is below"
        )
    except discord.Forbidden:
        print(f"Missing permissions to post in the system channel of {g.name}")
    except discord.HTTPException as e:
        print(f"Failed to send message: {e}")
    else:
        try:
            thread = await message.create_thread(
                name=event.name, auto_archive_duration=THREAD_AUTO_ARCHIVE_MINUTES
            )
            if event.creator_id:
                await thread.add_user(discord.Object(id=event.creator_id))
        except discord.HTTPException as e:
            print(f"Failed to set up thread for event {event.name}: {e}")


# Add people to the event's thread when they mark themselves as interested
@bot.event
async def on_scheduled_event_user_add(event: discord.ScheduledEvent, user: discord.User):
    try:
        thread = await find_event_thread(event)
        if thread is None:
            print(f"No thread found for event {event.name}, so {user} wasn't added. "
                  "If the event has a thread, check the bot has Read Message History")
            return
        if thread.archived:
            await thread.edit(archived=False)
        await thread.add_user(user)
    except discord.HTTPException as e:
        print(f"Failed to add {user} to thread for event {event.name}: {e}")


# Threads archive when inactive, so reopen any whose event hasn't finished yet
@tasks.loop(hours=1)
async def reopen_event_threads():
    guild = bot.get_guild(GUILD_ID)
    if guild is None:
        return
    for event in guild.scheduled_events:
        if event.status not in UPCOMING_STATUSES:
            continue
        try:
            thread = await find_event_thread(event)
            if thread and thread.archived:
                await thread.edit(archived=False)
        except Exception as e:
            # Catch everything, since an unhandled error would stop the loop for good
            print(f"Failed to reopen thread for event {event.name}: {e}")


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    guild = discord.Object(id=GUILD_ID)

    print("Commands in tree before sync:")
    for cmd in bot.tree.get_commands():
        print(f"- {cmd.name}")
    try:
        synced = await bot.tree.sync(guild=guild)
        print(f"Synced {len(synced)} command(s) to guild.")
        print("Guild commands:")
        for cmd in bot.tree.get_commands(guild=discord.Object(id=GUILD_ID)):
            print(f"- {cmd.name}")
    except Exception as e:
        print(f"Sync error: {e}")

    # on_ready can fire more than once
    if not reopen_event_threads.is_running():
        reopen_event_threads.start()

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)