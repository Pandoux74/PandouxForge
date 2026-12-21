import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.team_repository import create_team, list_teams, get_team


def register_team_commands(tree):

    team_group = app_commands.Group(
        name="team",
        description="Manage esports teams"
    )

    @team_group.command(
        name="create",
        description="Create a new esports team"
    )
    @app_commands.describe(
        name="Name of your team",
        tag="Short team tag",
        game="Game played by your team"
    )
    async def create(
        interaction: discord.Interaction,
        name: str,
        tag: str,
        game: str
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            team_id = await asyncio.to_thread(
                create_team,
                interaction.guild_id,
                name,
                tag,
                game,
                interaction.user.id
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to create team")
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Team created successfully!",
            description="Welcome to the ArenaForge competition.",
            color=0x22C55E
        )

        embed.add_field(name="Team", value=name.strip())
        embed.add_field(name="Tag", value=tag.strip())
        embed.add_field(name="Game", value=game.strip())
        embed.add_field(
            name="Captain",
            value=interaction.user.mention
        )
        embed.add_field(name="Team ID", value=str(team_id))

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    @team_group.command(
        name="list",
        description="List registered esports teams"
    )
    @app_commands.describe(page="Page number")
    async def teams_list(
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
            teams = await asyncio.to_thread(
                list_teams,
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
            logging.exception("Failed to list teams")
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if not teams:
            await interaction.followup.send(
                "No teams found on this page.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="ArenaForge — Registered Teams",
            description="Esports teams registered on this server.",
            color=0x7C3AED
        )

        for team in teams[:10]:
            team_id, name, tag, game, captain_id = team

            embed.add_field(
                name=f"#{team_id} — {name} [{tag}]",
                value=f"Game: {game}\nCaptain: <@{captain_id}>",
                inline=False
            )

        footer = f"ArenaForge | Page {page}"

        if len(teams) > 10:
            footer += f" | Next page: {page + 1}"

        embed.set_footer(text=footer)

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    @team_group.command(
        name="info",
        description="Display detailed team information"
    )
    @app_commands.describe(team_id="Unique team identifier")
    async def info(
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

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to retrieve team")
            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        if team is None:
            await interaction.followup.send(
                "Team not found.",
                ephemeral=True
            )
            return

        team_id, name, tag, game, captain_id, created_at = team

        embed = discord.Embed(
            title=f"{name} [{tag}]",
            description="ArenaForge — Team Profile",
            color=0x7C3AED
        )

        embed.add_field(name="Team ID", value=str(team_id))
        embed.add_field(name="Game", value=game)
        embed.add_field(
            name="Captain",
            value=f"<@{captain_id}>"
        )
        embed.add_field(
            name="Created at (UTC)",
            value=str(created_at),
            inline=False
        )

        embed.set_footer(text="ArenaForge | Team Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    tree.add_command(team_group)