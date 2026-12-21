import discord


def register_general_commands(tree, client):

    @tree.command(name="ping", description="Check bot latency")
    async def ping(interaction: discord.Interaction):
        latency = round(client.latency * 1000)

        await interaction.response.send_message(
            f"Pong! Latency: {latency} ms"
        )