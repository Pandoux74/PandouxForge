import os
import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("DISCORD_TOKEN")

if not token:
    raise RuntimeError("DISCORD_TOKEN is missing")


class ArenaForge(discord.Client):
    async def setup_hook(self):
        await tree.sync()


intents = discord.Intents.default()
client = ArenaForge(intents=intents)
tree = app_commands.CommandTree(client)


@client.event
async def on_ready():
    print(f"ArenaForge connected as {client.user}")


@tree.command(name="ping", description="Check bot latency")
async def ping(interaction: discord.Interaction):
    latency = round(client.latency * 1000)
    await interaction.response.send_message(
        f"Pong! Latency: {latency} ms"
    )


client.run(token)