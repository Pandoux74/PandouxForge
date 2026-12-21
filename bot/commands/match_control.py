import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.match_lifecycle import finalize_match


def register_match_control(tree):

    match_group = tree.get_command("match")

    if not isinstance(match_group, app_commands.Group):
        raise RuntimeError("Match command group is missing.")

    @match_group.command(
        name="finalize",
        description="Finalize and lock match results"
    )
    @app_commands.describe(
        match_id="Unique match identifier",
        confirm="Confirm finalization"
    )
    async def finalize(
        interaction: discord.Interaction,
        match_id: int,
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
                "Set confirm to True to finalize this match.",
                ephemeral=True
            )
            return

        can_manage_server = (
            isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )

        await interaction.response.defer(ephemeral=True)

        try:
            name, match_number, result_count = await asyncio.to_thread(
                finalize_match,
                interaction.guild_id,
                match_id,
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
            logging.exception("Failed to finalize match")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Game {match_number} finalized!",
            description=name,
            color=0x22C55E
        )

        embed.add_field(name="Match ID", value=str(match_id))

        embed.add_field(
            name="Validated results",
            value=str(result_count)
        )

        embed.add_field(name="Status", value="FINALIZED")

        embed.set_footer(text="ArenaForge | Results locked")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True
        )