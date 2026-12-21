import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.team_repository import create_team


def register_team_commands(tree):

    team_group = app_commands.Group(
        name="team",
        description="Manage esports teams"
    )

    @team_group.command(
        name="create",
        description="Create a new esports team"
    )
    @app_commands.describe(
        name="Name of your team",
        tag="Short team tag",
        game="Game played by your team"
    )
    async def create(
        interaction: discord.Interaction,
        name: str,
        tag: str,
        game: str
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            team_id = await asyncio.to_thread(
                create_team,
                interaction.guild_id,
                name,
                tag,
                game,
                interaction.user.id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to create team")
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Team created successfully!",
            description="Welcome to the ArenaForge competition.",
            color=0x22C55E
        )

        embed.add_field(name="Team", value=name.strip())
        embed.add_field(name="Tag", value=tag.strip())
        embed.add_field(name="Game", value=game.strip())
        embed.add_field(
            name="Captain",
            value=interaction.user.mention
        )
        embed.add_field(name="Team ID", value=str(team_id))

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    tree.add_command(team_group)