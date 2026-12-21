import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.scoring_queries import get_match_leaderboard


def register_leaderboard_commands(tree):

    match_group = tree.get_command("match")

    if not isinstance(match_group, app_commands.Group):
        raise RuntimeError("Match command group is missing.")

    @match_group.command(
        name="leaderboard",
        description="Display the match leaderboard"
    )
    @app_commands.describe(match_id="Unique match identifier")
    async def leaderboard(
        interaction: discord.Interaction,
        match_id: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            (
                name,
                match_number,
                status,
                results,
                registered_count
            ) = await asyncio.to_thread(
                get_match_leaderboard,
                interaction.guild_id,
                match_id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to retrieve match leaderboard")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if not results:
            await interaction.followup.send(
                "No results have been recorded for this match.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Game {match_number} — Leaderboard",
            description=(
                f"{name}\n"
                f"Results: {len(results)}/{registered_count}\n"
                f"Status: {status.upper()}"
            ),
            color=0xEAB308
        )

        previous_points = None
        rank = 0

        for position, row in enumerate(results, start=1):

            team_name, tag, placement, kills, placement_points, total = row

            if total != previous_points:
                rank = position

            previous_points = total

            embed.add_field(
                name=f"#{rank} — {team_name} [{tag}]",
                value=(
                    f"Placement: Top {placement}\n"
                    f"Kills: {kills}\n"
                    f"Placement points: {placement_points}\n"
                    f"Total: {total} points"
                ),
                inline=False
            )

        footer = "ArenaForge | Apex Scoring"

        if status == "open":
            footer += " | Provisional results"

        embed.set_footer(text=footer)

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )