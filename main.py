import os
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from zoneinfo import ZoneInfo

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))
# SKIP_ROLES should not be listed when the server's roles are displayed
SKIP_ROLES = ["@everyone", "Server Booster", "potato-bot"]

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


# Post event notifications to system channel
@bot.event
async def on_scheduled_event_create(event: discord.ScheduledEvent):
    g = event.guild
    try:
        pacific_time = event.start_time.astimezone(ZoneInfo("America/Los_Angeles"))
        await g.system_channel.send(
            f"🗓️ {event.creator} created an event: **{event.name}** on {pacific_time.strftime('%B %d at %I:%M %p %Z')}" +
            (f"\nℹ️ {event.description}\n" if event.description else "")
        )
    except discord.Forbidden:
        print(f"Missing permissions to post in the system channel of {g.name}")
    except discord.HTTPException as e:
        print(f"Failed to send message: {e}")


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

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)