import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.membership_repository import leave_team, kick_member


def register_roster_commands(tree):

    team_group = tree.get_command("team")

    if not isinstance(team_group, app_commands.Group):
        raise RuntimeError("Team command group is missing.")

    @team_group.command(
        name="leave",
        description="Leave your esports team"
    )
    @app_commands.describe(team_id="Unique team identifier")
    async def leave(
        interaction: discord.Interaction,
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
            name, tag = await asyncio.to_thread(
                leave_team,
                interaction.guild_id,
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
            logging.exception("Failed to leave team")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Team left successfully",
            description=f"You have left {name} [{tag}].",
            color=0xF59E0B
        )

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )

    @team_group.command(
        name="kick",
        description="Remove a player from your team"
    )
    @app_commands.describe(
        team_id="Unique team identifier",
        player="Player to remove from the team"
    )
    async def kick(
        interaction: discord.Interaction,
        team_id: int,
        player: discord.Member
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            name, tag = await asyncio.to_thread(
                kick_member,
                interaction.guild_id,
                team_id,
                interaction.user.id,
                player.id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to remove team member")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Player removed",
            description=f"{player.mention} was removed from {name} [{tag}].",
            color=0xEF4444
        )

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )