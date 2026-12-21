import os

import discord
from discord import app_commands
from dotenv import load_dotenv

from database.init_db import init_db

from bot.commands.general import register_general_commands
from bot.commands.teams import register_team_commands
from bot.commands.members import register_member_commands
from bot.commands.invitations import register_invitation_commands
from bot.commands.roster_actions import register_roster_commands
from bot.commands.ownership import register_ownership_commands

from bot.commands.tournaments import register_tournament_commands
from bot.commands.tournament_views import register_tournament_views
from bot.commands.registrations import register_registration_commands
from bot.commands.tournament_participants import register_participant_commands
from bot.commands.tournament_control import register_tournament_control

from bot.commands.matches import register_match_commands
from bot.commands.match_results import register_match_result_commands
from bot.commands.leaderboards import register_leaderboard_commands
from bot.commands.match_control import register_match_control
from bot.commands.tournament_leaderboard import (
    register_tournament_leaderboard,
)


load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing from .env")


init_db()


class ArenaForge(discord.Client):

    async def setup_hook(self):
        synced = await tree.sync()

        print(f"Synced {len(synced)} commands")

        for command in synced:
            print(f"Registered: /{command.name}")


intents = discord.Intents.default()

client = ArenaForge(intents=intents)

tree = app_commands.CommandTree(client)


# General commands

register_general_commands(tree, client)


# Team management

register_team_commands(tree)
register_member_commands(tree)
register_invitation_commands(tree)
register_roster_commands(tree)
register_ownership_commands(tree)


# Tournament management

register_tournament_commands(tree)
register_tournament_views(tree)
register_registration_commands(tree)
register_participant_commands(tree)
register_tournament_control(tree)


# Match management and Apex scoring

register_match_commands(tree)
register_match_result_commands(tree)
register_leaderboard_commands(tree)
register_match_control(tree)


# Overall tournament leaderboard

register_tournament_leaderboard(tree)


@client.event
async def on_ready():
    print(f"ArenaForge connected as {client.user}")


if __name__ == "__main__":
    client.run(TOKEN)