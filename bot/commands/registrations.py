import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.registration_repository import (
    register_team,
    unregister_team
)


def register_registration_commands(tree):

    tournament_group = tree.get_command("tournament")

    if not isinstance(tournament_group, app_commands.Group):
        raise RuntimeError("Tournament command group is missing.")

    @tournament_group.command(
        name="register",
        description="Register your team for a tournament"
    )
    @app_commands.describe(
        tournament_id="Unique tournament identifier",
        team_id="Unique team identifier"
    )
    async def register(
        interaction: discord.Interaction,
        tournament_id: int,
        team_id: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            name, team_name, tag, count, maximum = await asyncio.to_thread(
                register_team,
                interaction.guild_id,
                tournament_id,
                team_id,
                interaction.user.id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to register team")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Registration successful!",
            description="Your team has joined the competition.",
            color=0x22C55E
        )

        embed.add_field(name="Tournament", value=name)
        embed.add_field(name="Team", value=f"{team_name} [{tag}]")
        embed.add_field(name="Registered teams", value=f"{count}/{maximum}")
        embed.add_field(name="Available slots", value=str(maximum - count))

        embed.set_footer(text="ArenaForge | Tournament Registration")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )

    @tournament_group.command(
        name="unregister",
        description="Withdraw your team from a tournament"
    )
    @app_commands.describe(
        tournament_id="Unique tournament identifier",
        team_id="Unique team identifier"
    )
    async def unregister(
        interaction: discord.Interaction,
        tournament_id: int,
        team_id: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            name, team_name, tag, count, maximum = await asyncio.to_thread(
                unregister_team,
                interaction.guild_id,
                tournament_id,
                team_id,
                interaction.user.id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to unregister team")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Registration cancelled",
            description="Your team has withdrawn from the tournament.",
            color=0xF59E0B
        )

        embed.add_field(name="Tournament", value=name)
        embed.add_field(name="Team", value=f"{team_name} [{tag}]")
        embed.add_field(name="Registered teams", value=f"{count}/{maximum}")
        embed.add_field(name="Available slots", value=str(maximum - count))

        embed.set_footer(text="ArenaForge | Tournament Registration")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )