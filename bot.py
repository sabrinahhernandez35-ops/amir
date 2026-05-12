import discord
from discord.ext import commands
import os
import random
import asyncio
import markovify
from dotenv import load_dotenv

# ======================
# ENV
# ======================
load_dotenv(dotenv_path=".env")

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise ValueError("DISCORD_TOKEN missing in .env")

# ======================
# DISCORD
# ======================
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ======================
# MEMORY
# ======================
MEMORY_DIR = "memories"
os.makedirs(MEMORY_DIR, exist_ok=True)

message_counter = {}

def file_path(channel_id):
    return f"{MEMORY_DIR}/{channel_id}.txt"

def save_message(channel_id, content):
    if not content:
        return
    if len(content) < 3:
        return
    if content.startswith("!"):
        return
    if "http" in content:
        return

    with open(file_path(channel_id), "a", encoding="utf-8") as f:
        f.write(content.lower() + "\n")

def generate_text(channel_id):

    try:
        path = file_path(channel_id)

        if not os.path.exists(path):
            return None

        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        lines = text.splitlines()

        # not enough data yet
        if len(lines) < 10:
            return random.choice(lines) if lines else "..."

        model = markovify.NewlineText(text, state_size=2)

        sentence = model.make_sentence(tries=200)

        # fallback chain
        if not sentence:
            sentence = random.choice(lines)

        return sentence

    except:
        return "..."

# ======================
# READY
# ======================
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

# ======================
# MAIN LOGIC
# ======================
@bot.event
async def on_message(message):

    if message.author.bot:
        return

    channel_id = message.channel.id

    # init counter
    if channel_id not in message_counter:
        message_counter[channel_id] = 0

    # save memory
    save_message(channel_id, message.content)

    # increment
    message_counter[channel_id] += 1

    # triggers
    mentioned = bot.user in message.mentions

    replied = (
        message.reference
        and message.reference.resolved
        and message.reference.resolved.author == bot.user
    )

    every_5_messages = message_counter[channel_id] >= 5

    should_reply = mentioned or replied or every_5_messages

    if should_reply:

        message_counter[channel_id] = 0

        async with message.channel.typing():
            await asyncio.sleep(random.uniform(1.0, 2.5))

            text = generate_text(channel_id)

            # FINAL SAFETY FALLBACK (NEVER SILENT)
            if not text:
                text = random.choice([
                    "bro 💀",
                    "idk what to say",
                    "what",
                    "..."
                ])

            # GenAI chaos layer
            if random.random() < 0.35:
                text += random.choice([
                    " 💀",
                    " 😭",
                    " bro",
                    " what",
                    " 💀💀",
                    " lmao",
                    " nah"
                ])

            await message.channel.send(text[:2000])

    await bot.process_commands(message)

# ======================
# RUN
# ======================
bot.run(TOKEN)
