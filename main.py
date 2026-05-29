import os
import asyncio
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DATABASE = "/data/applications.db" if os.path.isdir("/data") else "applications.db"
DISCORD_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")

bot = None
tree = None


def init_db():
    conn = sqlite3.connect(DATABASE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            age INTEGER NOT NULL,
            find_us TEXT NOT NULL,
            why_join TEXT NOT NULL,
            hours INTEGER NOT NULL,
            discord_username TEXT NOT NULL,
            steam_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def setup_bot():
    global bot, tree
    import discord
    from discord import app_commands

    intents = discord.Intents.default()
    intents.message_content = True
    bot = discord.Client(intents=intents)
    tree = app_commands.CommandTree(bot)

    class AppGroup(app_commands.Group):
        name = "app"
        description = "Manage clan applications"

        @app_commands.command(name="view", description="View a specific application by ID")
        @app_commands.describe(app_id="The application number to view")
        async def view(self, interaction: discord.Interaction, app_id: int):
            import aiosqlite
            async with aiosqlite.connect(DATABASE) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("SELECT * FROM applications WHERE id = ?", (app_id,)) as cursor:
                    row = await cursor.fetchone()

            if not row:
                await interaction.response.send_message(f"Application #{app_id} not found.", ephemeral=True)
                return

            status_emoji = "⏳" if row["status"] == "pending" else "✅" if row["status"] == "accepted" else "❌"

            embed = discord.Embed(
                title=f"Application #{row['id']} {status_emoji}",
                color=0xFFFFFF if row["status"] == "pending" else 0x00FF00 if row["status"] == "accepted" else 0xFF0000,
                timestamp=datetime.fromisoformat(row["created_at"])
            )
            embed.add_field(name="Role", value=row["role"], inline=True)
            embed.add_field(name="Age", value=str(row["age"]), inline=True)
            embed.add_field(name="Hours", value=str(row["hours"]), inline=True)
            embed.add_field(name="How Found Us", value=row["find_us"], inline=False)
            embed.add_field(name="Why Join", value=row["why_join"], inline=False)
            embed.add_field(name="Discord", value=row["discord_username"], inline=True)
            embed.add_field(name="Steam ID", value=row["steam_id"], inline=True)
            embed.add_field(name="Status", value=row["status"].upper(), inline=True)
            embed.set_footer(text="NULL Clan Applications")

            await interaction.response.send_message(embed=embed)

        @app_commands.command(name="accept", description="Accept an application by ID")
        @app_commands.describe(app_id="The application number to accept")
        async def accept(self, interaction: discord.Interaction, app_id: int):
            import aiosqlite
            async with aiosqlite.connect(DATABASE) as db:
                async with db.execute("SELECT id FROM applications WHERE id = ?", (app_id,)) as cursor:
                    row = await cursor.fetchone()

                if not row:
                    await interaction.response.send_message(f"Application #{app_id} not found.", ephemeral=True)
                    return

                await db.execute("UPDATE applications SET status = 'accepted' WHERE id = ?", (app_id,))
                await db.commit()

            await interaction.response.send_message(f"✅ Application #{app_id} has been **accepted**.")

        @app_commands.command(name="deny", description="Deny an application by ID")
        @app_commands.describe(app_id="The application number to deny")
        async def deny(self, interaction: discord.Interaction, app_id: int):
            import aiosqlite
            async with aiosqlite.connect(DATABASE) as db:
                async with db.execute("SELECT id FROM applications WHERE id = ?", (app_id,)) as cursor:
                    row = await cursor.fetchone()

                if not row:
                    await interaction.response.send_message(f"Application #{app_id} not found.", ephemeral=True)
                    return

                await db.execute("UPDATE applications SET status = 'denied' WHERE id = ?", (app_id,))
                await db.commit()

            await interaction.response.send_message(f"❌ Application #{app_id} has been **denied**.")

        @app_commands.command(name="listall", description="List all applications and their status")
        async def listall(self, interaction: discord.Interaction):
            import aiosqlite
            async with aiosqlite.connect(DATABASE) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("SELECT id, role, discord_username, hours, status, created_at FROM applications ORDER BY id DESC LIMIT 25") as cursor:
                    rows = await cursor.fetchall()

            if not rows:
                await interaction.response.send_message("No applications found.", ephemeral=True)
                return

            embed = discord.Embed(
                title="📋 All Applications",
                color=0xFFFFFF,
                description=""
            )

            for row in rows:
                status_emoji = "⏳" if row["status"] == "pending" else "✅" if row["status"] == "accepted" else "❌"
                embed.description += (
                    f"**#{row['id']}** | {status_emoji} {row['status'].upper()} | "
                    f"{row['role']} | {row['discord_username']} | {row['hours']}hrs\n"
                )

            embed.set_footer(text="NULL Clan Applications • Showing last 25")
            await interaction.response.send_message(embed=embed)

    tree.add_command(AppGroup())

    @bot.event
    async def on_ready():
        await tree.sync()
        print(f"Bot logged in as {bot.user} and synced commands.")


@asynccontextmanager
async def lifespan(a):
    init_db()
    if DISCORD_TOKEN:
        setup_bot()
        asyncio.create_task(bot.start(DISCORD_TOKEN))
    yield
    if bot and bot.is_ready():
        await bot.close()


app = FastAPI(title="NULL Clan API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ApplicationCreate(BaseModel):
    role: str
    age: int
    findUs: str
    whyJoin: str
    hours: int
    discord: str
    steamId: str


@app.post("/api/apply")
async def create_application(data: ApplicationCreate):
    import aiosqlite

    created_at = datetime.utcnow().isoformat()

    async with aiosqlite.connect(DATABASE) as db:
        cursor = await db.execute(
            """INSERT INTO applications (role, age, find_us, why_join, hours, discord_username, steam_id, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
            (data.role, data.age, data.findUs, data.whyJoin, data.hours, data.discord, data.steamId, created_at)
        )
        app_id = cursor.lastrowid
        await db.commit()

    if bot and bot.is_ready():
        import discord as disc
        for guild in bot.guilds:
            for channel in guild.text_channels:
                if "application" in channel.name.lower() or "apps" in channel.name.lower() or "general" in channel.name.lower():
                    embed = disc.Embed(
                        title=f"📥 New Application #{app_id}",
                        color=0xFFFFFF,
                        timestamp=datetime.fromisoformat(created_at)
                    )
                    embed.add_field(name="Role", value=data.role, inline=True)
                    embed.add_field(name="Age", value=str(data.age), inline=True)
                    embed.add_field(name="Hours", value=str(data.hours), inline=True)
                    embed.add_field(name="Discord", value=data.discord, inline=True)
                    embed.add_field(name="Steam ID", value=data.steamId, inline=True)
                    embed.set_footer(text="Use /app view " + str(app_id) + " to see full details")
                    try:
                        await channel.send(embed=embed)
                    except Exception:
                        pass
                    break
            break

    return {"success": True, "id": app_id}


@app.get("/api/health")
async def health():
    return {"status": "ok", "bot_ready": bot.is_ready() if bot else False}
