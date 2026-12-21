import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.team_repository import get_team, get_team_members


def register_member_commands(tree):

    team_group = tree.get_command("team")

    if not isinstance(team_group, app_commands.Group):
        raise RuntimeError("Team command group is missing.")

    @team_group.command(
        name="members",
        description="Display team members"
    )
    @app_commands.describe(team_id="Unique team identifier")
    async def members(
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
            team = await asyncio.to_thread(
                get_team,
                interaction.guild_id,
                team_id
            )

            if team is None:
                await interaction.followup.send(
                    "Team not found.",
                    ephemeral=True
                )
                return

            roster = await asyncio.to_thread(
                get_team_members,
                interaction.guild_id,
                team_id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to retrieve team members")
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        team_id, name, tag, game, captain_id, created_at = team

        embed = discord.Embed(
            title=f"{name} [{tag}] — Roster",
            description=f"Game: {game}",
            color=0x7C3AED
        )

        for user_id, joined_at in roster[:20]:

            role = "Captain" if user_id == captain_id else "Player"

            embed.add_field(
                name=role,
                value=f"<@{user_id}>",
                inline=False
            )

        if len(roster) > 20:
            embed.description += "\nShowing the first 20 members."

        embed.set_footer(
            text=f"ArenaForge | Total members: {len(roster)}"
        )

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )