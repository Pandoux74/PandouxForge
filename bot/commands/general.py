import discord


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

        embed.add_field(
            name="General Commands",
            value="/ping — Check bot latency\n"
                  "/help — Show available commands",
            inline=False
        )

        embed.set_footer(
            text="ArenaForge | Developed by Pandoux74"
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )