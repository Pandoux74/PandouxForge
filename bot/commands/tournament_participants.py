import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.tournament_queries import get_registered_teams


def register_participant_commands(tree):

    tournament_group = tree.get_command("tournament")

    if not isinstance(tournament_group, app_commands.Group):
        raise RuntimeError("Tournament command group is missing.")

    @tournament_group.command(
        name="teams",
        description="Display teams registered for a tournament"
    )
    @app_commands.describe(
        tournament_id="Unique tournament identifier",
        page="Page number"
    )
    async def participants(
        interaction: discord.Interaction,
        tournament_id: int,
        page: int = 1
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            tournament_name, teams = await asyncio.to_thread(
                get_registered_teams,
                interaction.guild_id,
                tournament_id,
                page
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to retrieve participants")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if not teams:
            await interaction.followup.send(
                "No registered teams found on this page.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=tournament_name,
            description="ArenaForge — Registered Teams",
            color=0x7C3AED
        )

        for team in teams[:10]:

            team_id, name, tag, captain_id = team

            embed.add_field(
                name=f"#{team_id} — {name} [{tag}]",
                value=f"Captain: <@{captain_id}>",
                inline=False
            )

        footer = f"ArenaForge | Page {page}"

        if len(teams) > 10:
            footer += f" | Next page: {page + 1}"

        embed.set_footer(text=footer)

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )