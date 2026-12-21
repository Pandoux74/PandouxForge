import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.match_repository import create_match


def register_match_commands(tree):

    match_group = app_commands.Group(
        name="match",
        description="Manage tournament matches"
    )

    @match_group.command(
        name="create",
        description="Create the next tournament match"
    )
    @app_commands.describe(
        tournament_id="Unique tournament identifier"
    )
    async def create(
        interaction: discord.Interaction,
        tournament_id: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        can_manage_server = (
            isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )

        await interaction.response.defer(ephemeral=True)

        try:
            match_id, match_number, name = await asyncio.to_thread(
                create_match,
                interaction.guild_id,
                tournament_id,
                interaction.user.id,
                can_manage_server
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to create match")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Game {match_number} created!",
            description=name,
            color=0x22C55E
        )

        embed.add_field(name="Match ID", value=str(match_id))
        embed.add_field(name="Game", value=str(match_number))
        embed.add_field(name="Status", value="OPEN")

        embed.set_footer(text="ArenaForge | Match Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )

    tree.add_command(match_group)