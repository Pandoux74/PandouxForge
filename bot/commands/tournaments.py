import asyncio
import logging
import sqlite3

import discord
from discord import app_commands

from database.tournament_repository import create_tournament


def register_tournament_commands(tree):

    tournament_group = app_commands.Group(
        name="tournament",
        description="Manage esports tournaments"
    )

    @tournament_group.command(
        name="create",
        description="Create a new esports tournament"
    )
    @app_commands.describe(
        name="Tournament name",
        game="Game played in the tournament",
        tournament_format="Competition format",
        max_teams="Maximum number of teams"
    )
    @app_commands.choices(
        tournament_format=[
            app_commands.Choice(
                name="Battle Royale",
                value="battle_royale"
            ),
            app_commands.Choice(
                name="Single Elimination",
                value="single_elimination"
            ),
            app_commands.Choice(
                name="Round Robin",
                value="round_robin"
            )
        ]
    )
    async def create(
        interaction: discord.Interaction,
        name: str,
        game: str,
        tournament_format: app_commands.Choice[str],
        max_teams: int
    ):

        if interaction.guild_id is None:
            await interaction.response.send_message(
                "This command must be used on a server.",
                ephemeral=True
            )
            return

        if (
            not isinstance(interaction.user, discord.Member)
            or not interaction.user.guild_permissions.manage_guild
        ):
            await interaction.response.send_message(
                "You need Manage Server permission to create tournaments.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            tournament_id = await asyncio.to_thread(
                create_tournament,
                interaction.guild_id,
                name,
                game,
                interaction.user.id,
                tournament_format.value,
                max_teams
            )

        except ValueError as error:
            await interaction.followup.send(
                str(error),
                ephemeral=True
            )
            return

        except sqlite3.Error:
            logging.exception("Failed to create tournament")

            await interaction.followup.send(
                "A database error occurred.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Tournament created successfully!",
            description=name.strip(),
            color=0x22C55E
        )

        embed.add_field(name="Tournament ID", value=str(tournament_id))
        embed.add_field(name="Game", value=game.strip())
        embed.add_field(name="Format", value=tournament_format.name)
        embed.add_field(name="Capacity", value=f"0 / {max_teams} teams")
        embed.add_field(name="Status", value="OPEN")
        embed.add_field(
            name="Organizer",
            value=interaction.user.mention
        )

        embed.set_footer(text="ArenaForge | Tournament Management")

        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none()
        )

    tree.add_command(tournament_group)