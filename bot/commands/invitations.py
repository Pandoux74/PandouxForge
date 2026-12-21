import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.invitation_repository import invite_member


def register_invitation_commands(tree):

    team_group = tree.get_command("team")

    if not isinstance(team_group, app_commands.Group):
        raise RuntimeError("Team command group is missing.")

    @team_group.command(
        name="invite",
        description="Invite a player to your team"
    )
    @app_commands.describe(
        team_id="Unique team identifier",
        player="Player to invite"
    )
    async def invite(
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

        if player.bot:
            await interaction.response.send_message(
                "You cannot invite a bot to your team.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            await asyncio.to_thread(
                invite_member,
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
            logging.exception("Failed to create invitation")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="ArenaForge — Team Invitation",
            description="You have been invited to join an esports team!",
            color=0x7C3AED
        )

        embed.add_field(
            name="Team ID",
            value=str(team_id)
        )

        embed.add_field(
            name="Server",
            value=interaction.guild.name
        )

        embed.add_field(
            name="Invited by",
            value=interaction.user.mention
        )

        embed.add_field(
            name="Expiration",
            value="48 hours",
            inline=False
        )

        embed.set_footer(text="ArenaForge | Team Management")

        try:
            await player.send(
                embed=embed,
                allowed_mentions=discord.AllowedMentions.none()
            )

        except discord.HTTPException:
            await interaction.followup.send(
                "Invitation saved, but the private message failed. "
                "Please notify the player manually.",
                ephemeral=True
            )
            return

        await interaction.followup.send(
            f"Invitation successfully sent to {player.mention}!",
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )