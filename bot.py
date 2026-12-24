import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
OWNER_ROLE_NAME = os.getenv("OWNER_ROLE_NAME", "Właściciel")

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def is_staff(interaction: discord.Interaction) -> bool:
    return interaction.user.guild_permissions.manage_guild or any(
        role.name == OWNER_ROLE_NAME for role in getattr(interaction.user, "roles", [])
    )

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Otwórz ticket", style=discord.ButtonStyle.green, emoji="🎫", custom_id="shop_open_ticket")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        if guild is None:
            return await interaction.response.send_message("Ta opcja działa tylko na serwerze.", ephemeral=True)

        existing = discord.utils.get(guild.text_channels, name=f"ticket-{interaction.user.id}")
        if existing:
            return await interaction.response.send_message(f"Masz już otwarty ticket: {existing.mention}", ephemeral=True)

        category = discord.utils.get(guild.categories, name="TICKETY")
        if category is None:
            category = await guild.create_category("TICKETY")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
        }
        staff_roles = [r for r in guild.roles if r.name in (OWNER_ROLE_NAME, "Administracja", "Support")]
        for role in staff_roles:
            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

        channel = await guild.create_text_channel(
            name=f"ticket-{interaction.user.id}", category=category, overwrites=overwrites
        )
        await channel.send(
            f"{interaction.user.mention} opisz, w czym możemy pomóc.\n"
            "**Ważne:** nie wysyłaj haseł, kodów logowania ani danych płatniczych. "
            "Obsługa nie powinna prosić Cię o hasło do konta."
        )
        await interaction.response.send_message(f"Utworzono ticket: {channel.mention}", ephemeral=True)

class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Zamknij ticket", style=discord.ButtonStyle.red, emoji="🔒", custom_id="shop_close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (is_staff(interaction) or interaction.channel.name.startswith("ticket-") and interaction.channel.name == f"ticket-{interaction.user.id}"):
            return await interaction.response.send_message("Nie masz uprawnień do zamknięcia tego ticketu.", ephemeral=True)
        await interaction.response.send_message("Ticket zostanie usunięty za 5 sekund.")
        import asyncio
        await asyncio.sleep(5)
        await interaction.channel.delete(reason=f"Ticket zamknięty przez {interaction.user}")

@bot.event
async def on_ready():
    bot.add_view(TicketView())
    bot.add_view(CloseTicketView())
    try:
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            bot.tree.copy_global_to(guild=guild)
            await bot.tree.sync(guild=guild)
        else:
            await bot.tree.sync()
    except Exception as e:
        print("Błąd synchronizacji komend:", e)
    print(f"Zalogowano jako {bot.user}")

@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name="powitanie")
    if channel:
        await channel.send(f"👋 Witaj {member.mention} na **{member.guild.name}**! Zapoznaj się z kanałem #regulamin.")

@bot.tree.command(name="setup", description="Tworzy podstawowe kanały i role sklepu.")
@app_commands.check(is_staff)
async def setup(interaction: discord.Interaction):
    guild = interaction.guild
    await interaction.response.defer(ephemeral=True)
    role_names = ["Właściciel", "Administracja", "Support", "Klient"]
    for name in role_names:
        if not discord.utils.get(guild.roles, name=name):
            await guild.create_role(name=name)
    categories = {
        "📌 INFORMACJE": ["powitanie", "regulamin", "ogłoszenia"],
        "🛒 SKLEP": ["oferta", "cennik", "opinie"],
        "💬 POMOC": ["otwórz-ticket"],
        "🔒 ADMINISTRACJA": ["panel-admina", "logi"],
    }
    for cat_name, channels in categories.items():
        category = discord.utils.get(guild.categories, name=cat_name) or await guild.create_category(cat_name)
        for ch_name in channels:
            if not discord.utils.get(guild.text_channels, name=ch_name):
                await guild.create_text_channel(ch_name, category=category)
    await interaction.followup.send("Gotowe! Utworzyłem podstawowe role, kategorie i kanały.", ephemeral=True)

@bot.tree.command(name="oferta", description="Wyświetla ofertę Spotify Premium.")
async def oferta(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎧 Spotify Premium Individual",
        description="12 miesięcy — 150 zł",
        color=discord.Color.green()
    )
    embed.add_field(name="Dostawa", value="Standardowo do 12 godzin; w wyjątkowych przypadkach do 24 godzin.", inline=False)
    embed.add_field(name="Informacje", value="Usługa TOP-UP do istniejącego konta. Nie obejmuje tworzenia nowego konta.", inline=False)
    embed.add_field(name="Bezpieczeństwo", value="Nie wysyłaj nikomu hasła ani kodów logowania. Korzystaj wyłącznie z bezpiecznej, oficjalnej metody aktywacji.", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="cennik", description="Wyświetla aktualny cennik.")
async def cennik(interaction: discord.Interaction):
    await interaction.response.send_message("💰 **Cennik**\n🎧 Spotify Premium Individual — 12 miesięcy: **150 zł**")

@bot.tree.command(name="ticket-panel", description="Wysyła panel do otwierania ticketów.")
@app_commands.check(is_staff)
async def ticket_panel(interaction: discord.Interaction):
    embed = discord.Embed(
        title="💬 Centrum pomocy",
        description="Kliknij przycisk poniżej, aby otworzyć prywatny ticket.\nNie podawaj haseł ani kodów logowania.",
        color=discord.Color.blurple()
    )
    await interaction.channel.send(embed=embed, view=TicketView())
    await interaction.response.send_message("Panel ticketów został wysłany.", ephemeral=True)

@bot.tree.command(name="zamknij", description="Zamyka bieżący ticket.")
async def zamknij(interaction: discord.Interaction):
    if not interaction.channel or not interaction.channel.name.startswith("ticket-"):
        return await interaction.response.send_message("Ta komenda działa tylko w tickecie.", ephemeral=True)
    if not (is_staff(interaction) or interaction.channel.name == f"ticket-{interaction.user.id}"):
        return await interaction.response.send_message("Nie masz uprawnień.", ephemeral=True)
    await interaction.response.send_message("Zamykanie ticketu za 5 sekund.")
    import asyncio
    await asyncio.sleep(5)
    await interaction.channel.delete(reason=f"Ticket zamknięty przez {interaction.user}")

if not TOKEN:
    raise RuntimeError("Brak DISCORD_TOKEN w pliku .env")

bot.run(TOKEN)