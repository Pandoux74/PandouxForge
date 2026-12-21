import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.result_repository import save_match_result


def register_match_result_commands(tree):

    match_group = tree.get_command("match")

    if not isinstance(match_group, app_commands.Group):
        raise RuntimeError("Match command group is missing.")

    @match_group.command(
        name="result",
        description="Record an Apex match result"
    )
    @app_commands.describe(
        match_id="Unique match identifier",
        team_id="Unique team identifier",
        placement="Final team placement",
        kills="Total team eliminations"
    )
    async def result(
        interaction: discord.Interaction,
        match_id: int,
        team_id: int,
        placement: int,
        kills: int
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
            (
                name,
                tag,
                match_number,
                placement_points,
                total_points
            ) = await asyncio.to_thread(
                save_match_result,
                interaction.guild_id,
                match_id,
                team_id,
                interaction.user.id,
                can_manage_server,
                placement,
                kills
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to record match result")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Game {match_number} — Result saved",
            description=f"{name} [{tag}]",
            color=0x22C55E
        )

        embed.add_field(name="Placement", value=f"Top {placement}")
        embed.add_field(name="Eliminations", value=str(kills))
        embed.add_field(name="Placement points", value=str(placement_points))

        embed.add_field(
            name="Kill points",
            value=str(kills)
        )

        embed.add_field(
            name="Total points",
            value=str(total_points),
            inline=False
        )

        embed.set_footer(text="ArenaForge | Apex Scoring")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )