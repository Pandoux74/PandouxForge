import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.ownership_repository import (
    transfer_ownership,
    delete_team
)


def register_ownership_commands(tree):

    team_group = tree.get_command("team")

    if not isinstance(team_group, app_commands.Group):
        raise RuntimeError("Team command group is missing.")

    @team_group.command(
        name="transfer",
        description="Transfer the team captain role"
    )
    @app_commands.describe(
        team_id="Unique team identifier",
        player="New team captain",
        confirm="Confirm ownership transfer"
    )
    async def transfer(
        interaction: discord.Interaction,
        team_id: int,
        player: discord.Member,
        confirm: bool = False
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        if not confirm:
            await interaction.response.send_message(
                "Set confirm to True to transfer ownership.",
                ephemeral=True
            )
            return

        if player.bot:
            await interaction.response.send_message(
                "A bot cannot become team captain.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            name, tag = await asyncio.to_thread(
                transfer_ownership,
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
            logging.exception("Failed to transfer ownership")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Ownership transferred!",
            description=f"The captain of {name} [{tag}] has changed.",
            color=0x22C55E
        )

        embed.add_field(
            name="Former Captain",
            value=interaction.user.mention
        )

        embed.add_field(
            name="New Captain",
            value=player.mention
        )

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    @team_group.command(
        name="delete",
        description="Permanently delete your esports team"
    )
    @app_commands.describe(
        team_id="Unique team identifier",
        confirm_name="Enter the team name to confirm deletion"
    )
    async def delete(
        interaction: discord.Interaction,
        team_id: int,
        confirm_name: str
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
                delete_team,
                interaction.guild_id,
                team_id,
                interaction.user.id,
                confirm_name
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to delete team")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Team permanently deleted",
            description=f"{name} [{tag}] has been deleted.",
            color=0xEF4444
        )

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )