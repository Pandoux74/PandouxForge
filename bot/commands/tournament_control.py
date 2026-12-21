import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.tournament_lifecycle import change_tournament_status


def register_tournament_control(tree):

    tournament_group = tree.get_command("tournament")

    if not isinstance(tournament_group, app_commands.Group):
        raise RuntimeError("Tournament command group is missing.")

    async def update_status(
        interaction,
        tournament_id,
        new_status,
        confirm
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        if not confirm:
            await interaction.response.send_message(
                "Set confirm to True to continue.",
                ephemeral=True
            )
            return

        can_manage_server = (
            isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )

        await interaction.response.defer(ephemeral=True)

        try:
            name, status = await asyncio.to_thread(
                change_tournament_status,
                interaction.guild_id,
                tournament_id,
                interaction.user.id,
                can_manage_server,
                new_status
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to update tournament status")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        colors = {
            "running": 0x7C3AED,
            "finished": 0x22C55E,
            "cancelled": 0xEF4444
        }

        embed = discord.Embed(
            title=f"Tournament {status}",
            description=name,
            color=colors.get(status, 0x7C3AED)
        )

        embed.add_field(
            name="Tournament ID",
            value=str(tournament_id)
        )

        embed.add_field(
            name="New status",
            value=status.upper()
        )

        embed.set_footer(text="ArenaForge | Tournament Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )

    @tournament_group.command(
        name="start",
        description="Start an esports tournament"
    )
    async def start(
        interaction: discord.Interaction,
        tournament_id: int,
        confirm: bool = False
    ):

        await update_status(
            interaction,
            tournament_id,
            "running",
            confirm
        )

    @tournament_group.command(
        name="finish",
        description="Finish an esports tournament"
    )
    async def finish(
        interaction: discord.Interaction,
        tournament_id: int,
        confirm: bool = False
    ):

        await update_status(
            interaction,
            tournament_id,
            "finished",
            confirm
        )

    @tournament_group.command(
        name="cancel",
        description="Cancel an esports tournament"
    )
    async def cancel(
        interaction: discord.Interaction,
        tournament_id: int,
        confirm: bool = False
    ):

        await update_status(
            interaction,
            tournament_id,
            "cancelled",
            confirm
        )