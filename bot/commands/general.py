import discord
from discord import app_commands


def register_general_commands(tree, client):

    @tree.command(name="ping", description="Check bot latency")
    async def ping(interaction: discord.Interaction):

        latency = round(client.latency * 1000)

        await interaction.response.send_message(
            f"Pong! Latency: {latency} ms"
        )

    @tree.command(name="help", description="Show available commands")
    async def help_command(interaction: discord.Interaction):

        embed = discord.Embed(
            title="ArenaForge — Help Center",
            description="Build. Compete. Conquer.",
            color=0x7C3AED
        )

        general_commands = []

        for command in tree.get_commands():

            if isinstance(command, app_commands.Command):
                general_commands.append(
                    f"`/{command.name}` — {command.description}"
                )

        if general_commands:
            embed.add_field(
                name="General Commands",
                value="\n".join(general_commands),
                inline=False
            )

        for group in tree.get_commands():

            if isinstance(group, app_commands.Group):

                commands = []

                for command in group.walk_commands():

                    if isinstance(command, app_commands.Command):
                        commands.append(
                            f"`/{command.qualified_name}`"
                            f" — {command.description}"
                        )

                if commands:
                    embed.add_field(
                        name=f"{group.name.capitalize()} Commands",
                        value="\n".join(commands),
                        inline=False
                    )

        embed.set_footer(
            text="ArenaForge v0.2.0-dev | Developed by Pandoux74"
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )