import discord
from discord.ext import commands
import random
import os

intents = discord.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)

rarities = {
    "Common": {
        "chance": 45,
        "color": 0x00FF00,
        "message": "✨ Fortune smiles upon you! • 🟩 Common Rarity",
        "image": "images/Blessings1.jpg"
    },
    "Rare": {
        "chance": 33,
        "color": 0x3498DB,
        "message": "🌠 Luck shimmers faintly... • 🔷 Rare Rarity",
        "image": "images/Blessings2.jpg"
    },
    "Epic": {
        "chance": 14,
        "color": 0x9B59B6,
        "message": "💫 A strange force stirs in your favor • 🟣 Epic Rarity",
        "image": "images/Blessings3.jpg"
    },
    "Legendary": {
        "chance": 7,
        "color": 0xF1C40F,
        "message": None,  # Will pick from variations
        "image": "images/Blessings3.jpg"
    },
    "Mythic": {
        "chance": 1,
        "color": 0xE74C3C,
        "message": None,  # Will pick from variations
        "image": None  # Images chosen per variation
    },
    "Bad": {
        "color": 0x2C2F33,
        "message": "☠️ Misfortune lingers in the air...",
        "image": "images/badluck.jpg"
    }
}

# Legendary blessing text variations (one image)
legendary_variations = [
    "🌟 Your golden chest gleams brighter — treasures within whisper of great value.",
    "🌟 The summoning winds favor you today — rare allies are stirring close.",
    "🌟 Myra's golden light guides your path — the mythic carriage draws nearer."
]

# Mythic blessing text + image variations
mythic_variations = [
    {
        "text": "🔥 Myra’s blazing favor ignites your fortune. For the next **3 hours**, the treasures within gold chests will heed your call — power and wealth surge toward you like never before.",
        "image": "images/mythic_goldchest.jpg"
    },
    {
        "text": "🔥 The chaotic winds of Myra swirl around you. For the next **3 hours**, the summons you pull will be of higher quality — mighty allies arise to fight by your side.",
        "image": "images/mythic_summons.jpg"
    },
    {
        "text": "🔥 Myra’s crimson gaze rests upon you. For the next **3 hours**, your carriages will be bountiful — their gifts overflowing with rare and wondrous bounty.",
        "image": "images/mythic_carriages.jpg"
    }
]

@bot.command()
@commands.cooldown(1, 86400, commands.BucketType.user)  # 24h cooldown per user
async def bless(ctx):
    roll = random.randint(1, 100)

    # Determine rarity by rolling (cumulative chances)
    if roll <= rarities["Mythic"]["chance"]:
        rarity = "Mythic"
    elif roll <= rarities["Legendary"]["chance"] + rarities["Mythic"]["chance"]:
        rarity = "Legendary"
    elif roll <= rarities["Epic"]["chance"] + rarities["Legendary"]["chance"] + rarities["Mythic"]["chance"]:
        rarity = "Epic"
    elif roll <= rarities["Rare"]["chance"] + rarities["Epic"]["chance"] + rarities["Legendary"]["chance"] + rarities["Mythic"]["chance"]:
        rarity = "Rare"
    elif roll <= 93:  # sum of good chances except bad
        rarity = "Common"
    else:
        rarity = "Bad"

    data = rarities[rarity]

    if rarity == "Legendary":
        blessing_text = random.choice(legendary_variations)
        image_path = data["image"]
    elif rarity == "Mythic":
        chosen = random.choice(mythic_variations)
        blessing_text = chosen["text"]
        image_path = chosen["image"]
    else:
        blessing_text = data["message"]
        image_path = data["image"]

    embed = discord.Embed(title=f"Myra's Blessing", description=blessing_text, color=data["color"])
    file = discord.File(image_path, filename="image.jpg")
    embed.set_image(url="attachment://image.jpg")
    embed.set_footer(text=f"{ctx.author.display_name} • {rarity} Blessing")

    await ctx.send(file=file, embed=embed)

    # For non-legendary/mythic, send the flair message separately
    if rarity not in ["Legendary", "Mythic"]:
        await ctx.send(data["message"])

@bless.error
async def bless_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        seconds = int(error.retry_after)
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        await ctx.send(f"🕒 You must wait {hours}h {minutes}m before blessing again.")
    else:
        await ctx.send("An error occurred. Please try again later.")

bot.run(os.getenv("DISCORD_TOKEN"))
