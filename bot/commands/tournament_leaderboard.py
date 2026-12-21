import asyncio
import sqlite3

import discord
from discord import app_commands

from database.tournament_scoring_queries import (
    get_tournament_leaderboard,
)


PAGE_SIZE = 10


def register_tournament_leaderboard(tree):
    tournament_group = tree.get_command("tournament")

    if not isinstance(tournament_group, app_commands.Group):
        raise RuntimeError("Tournament command group not found.")

    @tournament_group.command(
        name="leaderboard",
        description="Display the overall tournament standings",
    )
    @app_commands.describe(
        tournament_id="Tournament identifier",
        page="Leaderboard page",
    )
    async def leaderboard(
        interaction: discord.Interaction,
        tournament_id: int,
        page: int = 1,
    ):
        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command is only available on a server.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            name, status, finalized_count, standings = (
                await asyncio.to_thread(
                    get_tournament_leaderboard,
                    interaction.guild_id,
                    tournament_id,
                )
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True,
            )
            return

        except sqlite3.Error:
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True,
            )
            return

        if finalized_count == 0:
            await interaction.followup.send(
                "No finalized games are available yet.",
                ephemeral=True,
            )
            return

        total_pages = max(
            1,
            (len(standings) + PAGE_SIZE - 1) // PAGE_SIZE,
        )

        if page < 1 or page > total_pages:
            await interaction.followup.send(
                f"Invalid page. Available pages: 1-{total_pages}.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title="ArenaForge — Tournament Leaderboard",
            description=(
                f"**{name}**\n"
                f"Finalized games: {finalized_count}\n"
                f"Registered teams: {len(standings)}\n"
                f"Status: {status.upper()}"
            ),
            color=discord.Color.gold(),
        )

        ranked_standings = []
        previous_points = None
        rank = 0

        for position, row in enumerate(standings, start=1):
            (
                team_name,
                tag,
                matches_played,
                total_kills,
                placement_points,
                total_points,
            ) = row

            if total_points != previous_points:
                rank = position

            previous_points = total_points

            ranked_standings.append((rank, row))

        start = (page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE

        medals = {
            1: "🥇",
            2: "🥈",
            3: "🥉",
        }

        for rank, row in ranked_standings[start:end]:
            (
                team_name,
                tag,
                matches_played,
                total_kills,
                placement_points,
                total_points,
            ) = row

            medal = medals.get(rank, "🏅")

            embed.add_field(
                name=f"{medal} #{rank} — {team_name} [{tag}]"[:256],
                value=(
                    f"Games played: {matches_played}\n"
                    f"Kills: {total_kills}\n"
                    f"Placement points: {placement_points}\n"
                    f"**Total: {total_points} points**"
                ),
                inline=False,
            )

        embed.set_footer(
            text=(
                f"ArenaForge | Apex Scoring | "
                f"Page {page}/{total_pages}"
            )
        )

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
        )