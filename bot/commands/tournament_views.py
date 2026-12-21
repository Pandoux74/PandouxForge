import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.tournament_queries import (
    list_tournaments,
    get_tournament
)


def register_tournament_views(tree):

    tournament_group = tree.get_command("tournament")

    if not isinstance(tournament_group, app_commands.Group):
        raise RuntimeError("Tournament command group is missing.")

    @tournament_group.command(
        name="list",
        description="List esports tournaments"
    )
    @app_commands.describe(page="Page number")
    async def tournaments_list(
        interaction: discord.Interaction,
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
            tournaments = await asyncio.to_thread(
                list_tournaments,
                interaction.guild_id,
                page
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to list tournaments")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if not tournaments:
            await interaction.followup.send(
                "No tournaments found on this page.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="ArenaForge — Tournaments",
            description="Discover esports competitions on this server.",
            color=0x7C3AED
        )

        for tournament in tournaments[:10]:

            tournament_id, name, game, fmt, maximum, status, count = tournament

            embed.add_field(
                name=f"#{tournament_id} — {name}",
                value=(
                    f"Game: {game}\n"
                    f"Format: {fmt.replace('_', ' ').title()}\n"
                    f"Teams: {count}/{maximum}\n"
                    f"Status: {status.upper()}"
                ),
                inline=False
            )

        footer = f"ArenaForge | Page {page}"

        if len(tournaments) > 10:
            footer += f" | Next page: {page + 1}"

        embed.set_footer(text=footer)

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )

    @tournament_group.command(
        name="info",
        description="Display detailed tournament information"
    )
    @app_commands.describe(
        tournament_id="Unique tournament identifier"
    )
    async def info(
        interaction: discord.Interaction,
        tournament_id: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            tournament = await asyncio.to_thread(
                get_tournament,
                interaction.guild_id,
                tournament_id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to retrieve tournament")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if tournament is None:
            await interaction.followup.send(
                "Tournament not found.",
                ephemeral=True
            )
            return

        (
            tournament_id,
            name,
            game,
            fmt,
            maximum,
            status,
            organizer_id,
            created_at,
            count
        ) = tournament

        status_colors = {
            "open": 0x22C55E,
            "running": 0x7C3AED,
            "finished": 0x64748B,
            "cancelled": 0xEF4444
        }

        embed = discord.Embed(
            title=name,
            description="ArenaForge — Tournament Details",
            color=status_colors.get(status, 0x7C3AED)
        )

        embed.add_field(
            name="Tournament ID",
            value=str(tournament_id)
        )

        embed.add_field(name="Game", value=game)

        embed.add_field(
            name="Format",
            value=fmt.replace("_", " ").title()
        )

        embed.add_field(
            name="Registered teams",
            value=f"{count} / {maximum}"
        )

        embed.add_field(
            name="Available slots",
            value=str(maximum - count)
        )

        embed.add_field(
            name="Status",
            value=status.upper()
        )

        embed.add_field(
            name="Organizer",
            value=f"<@{organizer_id}>"
        )

        embed.add_field(
            name="Created at (UTC)",
            value=str(created_at),
            inline=False
        )

        embed.set_footer(text="ArenaForge | Tournament Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )